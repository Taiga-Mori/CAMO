"""Person tracking and per-person anonymization of videos and images."""
from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Callable

import cv2
import numpy as np

import bisect

from .lineart import DEFAULT_LINE_STYLE, LINE_STYLES, LineArt
from .models import FACE_DETECTOR, ffmpeg_exe, model_file

# progress(value 0..1, message template, parameters); it may raise to cancel the work.
Progress = Callable[..., None] | None
Warn = Callable[[str], None] | None

IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
VIDEO_SUFFIXES = {".mp4", ".mov", ".m4v", ".avi", ".mkv", ".webm", ".wmv", ".mpg", ".mpeg", ".mts", ".m2ts"}
MODES = {"none", "face_swap", "mosaic", "blackout"}


@dataclass
class TrackingSettings:
    conf: float = 0.25
    iou: float = 0.45
    imgsz: int = 640
    tracker_type: str = "bytetrack"
    track_high_thresh: float = 0.5
    track_low_thresh: float = 0.1
    new_track_thresh: float = 0.6
    track_buffer: int = 30
    match_thresh: float = 0.8


@dataclass
class SwapSettings:
    model: str = "hyperswap_1a_256"
    model_path: str | None = None
    max_yaw: float | None = None    # 顔の左右の向きの上限（度）。None なら制限なし
    max_pitch: float | None = None  # 顔の上下の向きの上限（度）。None なら制限なし
    detect_size: int = 1280


def report(callback: Progress, value: float, message: str, **params) -> None:
    if callback is not None:
        callback(max(0.0, min(value, 1.0)), message, params)


def is_image(path: Path | str) -> bool:
    return Path(path).suffix.lower() in IMAGE_SUFFIXES


def resolve_torch_device(device: str, warn: Warn = None) -> str:
    """The device for YOLO: a CUDA index, mps or cpu."""
    try:
        import torch

        if device.isdigit() and torch.cuda.is_available() and int(device) < torch.cuda.device_count():
            return device
        if device == "mps" and torch.backends.mps.is_available():
            return device
    except Exception:
        pass
    if device != "cpu" and warn:
        warn(f"Person tracking fell back from {device} to the CPU because the device was unavailable.")
    return "cpu"


def cache_folder(cache_root: Path, media: Path) -> Path:
    stat = media.stat()
    key = f"{media.resolve()}|{stat.st_size}|{stat.st_mtime_ns}"
    folder = Path(cache_root) / hashlib.sha1(key.encode()).hexdigest()[:16]
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def load_analysis(path: Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def save_analysis(path: Path, payload: dict) -> None:
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    temporary.replace(path)


def tracker_file(folder: Path, settings: TrackingSettings) -> Path:
    tracker = "botsort" if settings.tracker_type == "botsort" else "bytetrack"
    config = {
        "tracker_type": tracker,
        "track_high_thresh": float(settings.track_high_thresh),
        "track_low_thresh": float(settings.track_low_thresh),
        "new_track_thresh": float(settings.new_track_thresh),
        "track_buffer": int(settings.track_buffer),
        "match_thresh": float(settings.match_thresh),
        "fuse_score": True,
    }
    if tracker == "botsort":
        config.update(gmc_method="sparseOptFlow", proximity_thresh=0.5, appearance_thresh=0.25, with_reid=False)
    path = folder / "tracker.yaml"
    path.write_text("".join(f"{key}: {value}\n" for key, value in config.items()), encoding="utf-8")
    return path


def crop_person(frame: np.ndarray, bbox) -> np.ndarray:
    height, width = frame.shape[:2]
    x1, y1, x2, y2 = bbox
    x1, y1 = max(0, min(int(x1), width - 1)), max(0, min(int(y1), height - 1))
    x2, y2 = max(x1 + 1, min(int(x2), width)), max(y1 + 1, min(int(y2), height))
    return frame[y1:y2, x1:x2]


def keypoints_of(result, index: int) -> list[list[float]]:
    if result.keypoints is None or result.keypoints.data is None:
        return []
    raw = result.keypoints.data[index].cpu().numpy()
    if raw.shape[-1] == 2:
        return [[float(x), float(y), 1.0] for x, y in raw]
    return [[float(x), float(y), float(c)] for x, y, c in raw]


def lerp(start: list[float], end: list[float], ratio: float) -> list[float]:
    return [float(a + (b - a) * ratio) for a, b in zip(start, end)]


def blend_detection(start: dict, end: dict, ratio: float) -> dict:
    """同じ人物の2つの検出の間（ratio: 0=start, 1=end）を線形補間する。顔の位置も補間する。"""
    near = start if ratio < 0.5 else end
    keypoints = near.get("keypoints", [])
    if len(start.get("keypoints", [])) == len(end.get("keypoints", [])):
        keypoints = [lerp(a, b, ratio) for a, b in zip(start["keypoints"], end["keypoints"])]
    blended = {"track_id": start["track_id"], "bbox": lerp(start["bbox"], end["bbox"], ratio),
               "confidence": float(min(start["confidence"], end["confidence"])), "keypoints": keypoints,
               "interpolated": True}
    first, second = start.get("face"), end.get("face")
    if first and second:
        blended["face"] = {"bbox": lerp(first["bbox"], second["bbox"], ratio),
                           "kps": [lerp(a, b, ratio) for a, b in zip(first["kps"], second["kps"])],
                           "score": float(min(first["score"], second["score"]))}
    elif near.get("face"):  # 顔が片方にしかないときは、近い方にあれば使う（無ければ入れ替えずに黒塗り）
        blended["face"] = near["face"]
    return blended


def interpolate_track_gaps(frames: list[dict]) -> int:
    """同じ人物が前後で見つかっている間の抜けを補間で埋める。"""
    observations: dict[int, list[tuple[int, dict]]] = {}
    for index, frame in enumerate(frames):
        frame.setdefault("raw_detection_count", len(frame["detections"]))
        for detection in frame["detections"]:
            observations.setdefault(int(detection["track_id"]), []).append((index, detection))
    filled = 0
    for track_id, seen in observations.items():
        for (start_index, start), (end_index, end) in zip(seen, seen[1:]):
            gap = end_index - start_index - 1
            for offset in range(1, gap + 1):
                frames[start_index + offset]["detections"].append(blend_detection(start, end, offset / (gap + 1)))
                filled += 1
    return filled


def detections_at(frames: list[dict], analyzed: list[int], index: int) -> dict:
    """元フレーム index の人物（と顔）。解析していないフレームは前後の解析フレームから補間する。

    前後どちらかにいる人物は必ず含める（処理漏れで素顔が出ないように）。
    前後どちらかで誰も検出されていなければ、そのフレームも「誰もいない」扱い（全体を隠す）にする。
    """
    position = bisect.bisect_left(analyzed, index)
    if position < len(analyzed) and analyzed[position] == index:
        return frames[position]
    before = frames[position - 1] if position > 0 else None
    after = frames[position] if position < len(frames) else None
    if before is None or after is None:
        return before or after
    blank = lambda frame: frame.get("raw_detection_count", len(frame["detections"])) == 0
    if blank(before) or blank(after):
        return {"frame_index": index, "detections": [], "raw_detection_count": 0}
    ratio = (index - before["frame_index"]) / (after["frame_index"] - before["frame_index"])
    first = {d["track_id"]: d for d in before["detections"]}
    second = {d["track_id"]: d for d in after["detections"]}
    detections = []
    for track_id in sorted(first.keys() | second.keys()):
        if track_id in first and track_id in second:
            detections.append(blend_detection(first[track_id], second[track_id], ratio))
        else:
            detections.append(dict(first.get(track_id) or second[track_id], interpolated=True))
    return {"frame_index": index, "detections": detections, "raw_detection_count": len(detections)}


def detect_faces(detector, image: np.ndarray, detections: list[dict]) -> None:
    """フレームの顔を検出し、各人物に割り当てて detection["face"] に入れる。"""
    from .faces import assign_faces

    if not detections:
        return
    for index, face in assign_faces(detector.detect(image), detections).items():
        detections[index]["face"] = {"bbox": [float(v) for v in face.bbox],
                                     "kps": [[float(x), float(y)] for x, y in face.kps], "score": float(face.score)}


def analyze(media: Path, cache_root: Path, weights: Path, settings: TrackingSettings, device: str,
            progress: Progress = None, warn: Warn = None, start: float = 0.0, end: float | None = None,
            fps: float | None = None, models_dir: Path | None = None, detect_size: int = 1280) -> Path:
    """動画の人物を追跡する（画像なら検出する）。解析結果の JSON のパスを返す。

    動画は start〜end（秒）の範囲だけを、fps（省略時は元の fps）で間引いて解析する。
    models_dir を渡すと、解析した各フレームで顔も検出し、人物ごとに保存する（顔の入れ替えに使う）。
    """
    from ultralytics import YOLO

    folder = cache_folder(cache_root, media)
    previews = folder / "previews"
    shutil.rmtree(previews, ignore_errors=True)
    previews.mkdir(parents=True)
    face_device = device  # 顔検出は ONNX Runtime で動かすので、指定のデバイスをそのまま使う
    device = resolve_torch_device(device, warn)
    detector = None
    if models_dir is not None:
        from .faces import SCRFD

        report(progress, 0.01, "Loading the face models")
        path = model_file(Path(models_dir), *FACE_DETECTOR, lambda value: report(
            progress, 0.01, "Downloading face models {percent}%", percent=round(value * 100)))
        detector = SCRFD(path, face_device, max_size=int(detect_size))
    report(progress, 0.02, "Loading the pose model")
    model = YOLO(str(weights))
    common = dict(verbose=False, conf=float(settings.conf), iou=float(settings.iou),
                  imgsz=int(settings.imgsz), device=device)

    if is_image(media):
        report(progress, 0.3, "Analyzing people")
        result = model.predict(source=str(media), **common)[0]
        image = result.orig_img
        height, width = image.shape[:2]
        detections, tracks = [], []
        if result.boxes is not None:
            for index, (bbox, conf) in enumerate(zip(result.boxes.xyxy.cpu().numpy(), result.boxes.conf.cpu().tolist())):
                person = index + 1
                box = [float(value) for value in bbox.tolist()]
                detections.append({"track_id": person, "bbox": box, "confidence": float(conf),
                                   "keypoints": keypoints_of(result, index)})
                thumbnail = previews / f"person_{person:04d}.jpg"
                cv2.imwrite(str(thumbnail), crop_person(image, box))
                tracks.append({"track_id": person, "frame_index": 0, "frames": 1, "thumbnail": str(thumbnail)})
        if detector is not None:
            detect_faces(detector, image, detections)
        info = {"fps": 0.0, "width": width, "height": height, "total_frames": 1}
        frames = [{"frame_index": 0, "detections": detections, "raw_detection_count": len(detections)}]
        interpolated = 0
    else:
        info = probe_video(media)
        source_fps = info["fps"] or 30.0
        first, last = frame_span(info, start, end)
        analysis_fps = min(float(fps), source_fps) if fps else source_fps
        indices = pick_frames(source_fps, first, last, analysis_fps)
        total = len(indices)
        frames, best = [], {}
        counts: dict[int, int] = {}
        report(progress, 0.05, "Analyzing people")
        tracker = str(tracker_file(folder, settings))
        reader = FrameReader(media)
        try:
            for done, frame_index in enumerate(indices, 1):
                image = reader.read(frame_index)
                if image is None:
                    break
                result = model.track(source=image, persist=True, tracker=tracker, **common)[0]
                payload = {"frame_index": frame_index, "time": frame_index / source_fps,
                           "detections": [], "raw_detection_count": 0}
                if result.boxes is not None and result.boxes.id is not None:
                    boxes = result.boxes.xyxy.cpu().numpy()
                    ids = result.boxes.id.int().cpu().tolist()
                    confs = result.boxes.conf.cpu().tolist()
                    for index, (bbox, track_id, conf) in enumerate(zip(boxes, ids, confs)):
                        box = [float(value) for value in bbox.tolist()]
                        payload["detections"].append({"track_id": int(track_id), "bbox": box, "confidence": float(conf),
                                                      "keypoints": keypoints_of(result, index)})
                        payload["raw_detection_count"] += 1
                        counts[int(track_id)] = counts.get(int(track_id), 0) + 1
                        score = max(0.0, box[2] - box[0]) * max(0.0, box[3] - box[1]) * float(conf)
                        if score > best.get(int(track_id), {}).get("score", -1):
                            thumbnail = previews / f"track_{int(track_id):04d}.jpg"
                            cv2.imwrite(str(thumbnail), crop_person(image, box))
                            best[int(track_id)] = {"track_id": int(track_id), "frame_index": frame_index,
                                                   "thumbnail": str(thumbnail), "score": score}
                if detector is not None:
                    detect_faces(detector, image, payload["detections"])
                frames.append(payload)
                report(progress, 0.05 + 0.9 * done / total, "Analyzing people {done}/{total}", done=done, total=total)
        finally:
            reader.release()
        if not frames:
            raise RuntimeError("No frames could be read in the chosen range.")
        info["range"] = {"start": first / source_fps, "end": (last + 1) / source_fps}
        info["analysis_fps"] = analysis_fps
        tracks = [{"track_id": track_id, "frame_index": item["frame_index"], "frames": counts[track_id],
                   "thumbnail": item["thumbnail"]} for track_id, item in sorted(best.items())]
        interpolated = interpolate_track_gaps(frames)

    payload = {
        "media": {"path": str(media), "kind": "image" if is_image(media) else "video", **info},
        "model": Path(weights).name,
        "tracking": asdict(settings),
        "interpolated_detections": interpolated,
        "faces_detected": detector is not None,
        "blank_frames": sum(1 for frame in frames if frame["raw_detection_count"] == 0),
        "tracks": tracks,
        "frames": frames,
    }
    path = folder / "analysis.json"
    save_analysis(path, payload)
    report(progress, 1.0, "Analysis complete")
    return path


def probe_video(path: Path) -> dict:
    """動画の fps・大きさ・フレーム数・長さ（秒）。"""
    capture = cv2.VideoCapture(str(path))
    if not capture.isOpened():
        raise RuntimeError(f"Could not open video: {path}")
    info = {"fps": float(capture.get(cv2.CAP_PROP_FPS) or 0.0),
            "width": int(capture.get(cv2.CAP_PROP_FRAME_WIDTH) or 0),
            "height": int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0),
            "total_frames": int(capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0)}
    capture.release()
    info["duration"] = info["total_frames"] / info["fps"] if info["fps"] else 0.0
    return info


def frame_span(info: dict, start: float = 0.0, end: float | None = None) -> tuple[int, int]:
    """start〜end（秒）に入る元フレームの番号の範囲 [first, last]。"""
    fps, total = info["fps"] or 30.0, max(1, info["total_frames"])
    first = min(total - 1, max(0, int(round(start * fps))))
    last = total - 1 if end is None else min(total - 1, int(round(end * fps)) - 1)
    if last < first:
        raise ValueError("The end must be after the start.")
    return first, last


def pick_frames(fps_in: float, first: int, last: int, fps_out: float) -> list[int]:
    """first〜last の元フレームから、fps_out の等間隔で選ぶフレームの番号。"""
    fps_in = fps_in or 30.0
    if fps_out >= fps_in:
        return list(range(first, last + 1))
    count = max(1, int((last - first + 1) / fps_in * fps_out))
    picked = [first + int(round(k * fps_in / fps_out)) for k in range(count)]
    return sorted({min(index, last) for index in picked})


class FrameReader:
    """動画から番号順にフレームを読む。間は grab で飛ばし、遠いときはシークする。"""

    def __init__(self, path: Path):
        self.capture = cv2.VideoCapture(str(path))
        if not self.capture.isOpened():
            raise RuntimeError(f"Could not open video: {path}")
        self.position = 0

    def read(self, index: int):
        if index < self.position or index - self.position > 300:
            self.capture.set(cv2.CAP_PROP_POS_FRAMES, index)
            self.position = int(self.capture.get(cv2.CAP_PROP_POS_FRAMES))
        while self.position < index:
            if not self.capture.grab():
                return None
            self.position += 1
        ok, frame = self.capture.read()
        self.position += 1
        return frame if ok else None

    def release(self):
        self.capture.release()


def summary(analysis: dict) -> dict:
    """The analysis without its per-frame data, for the interface."""
    # 画面には解析したフレーム数だけを渡す（フレームごとの結果は重いので送らない）
    result = {key: value for key, value in analysis.items() if key != "frames"}
    result["frame_count"] = len(analysis.get("frames", []))
    return result


def face_region(bbox: list[float], keypoints: list[list[float]], frame_shape) -> tuple[int, int, int, int]:
    """A box that covers the head, from the pose keypoints (or the top of the person box)."""
    frame_h, frame_w = frame_shape[:2]
    x1, y1, x2, y2 = bbox
    width, height = max(1.0, x2 - x1), max(1.0, y2 - y1)
    head = [(x, y) for x, y, conf in keypoints[:5] if conf >= 0.3 and x > 0 and y > 0]
    shoulders = [(x, y) for x, y, conf in keypoints[5:7] if conf >= 0.3 and x > 0 and y > 0]
    if head:
        xs, ys = [p[0] for p in head], [p[1] for p in head]
        center_x = sum(xs) / len(xs)
        head_width = max(max(xs) - min(xs), width * 0.2)
        top, bottom = min(ys), max(ys)
        if shoulders:
            bottom = min(max(p[1] for p in shoulders), y1 + height * 0.55)
        face_w = max(head_width * 2.1, width * 0.26)
        face_h = max((bottom - top) * 1.8, height * 0.22)
        fx1, fy1 = center_x - face_w / 2, top - face_h * 0.25
        fx2, fy2 = center_x + face_w / 2, fy1 + face_h
    else:
        fx1, fx2, fy1, fy2 = x1 + width * 0.2, x2 - width * 0.2, y1, y1 + height * 0.35
    fx1 = max(0, min(int(fx1), frame_w - 1))
    fy1 = max(0, min(int(fy1), frame_h - 1))
    return fx1, fy1, max(fx1 + 1, min(int(fx2), frame_w)), max(fy1 + 1, min(int(fy2), frame_h))


def face_box_region(face_bbox: list[float], frame_shape) -> tuple[int, int, int, int]:
    """顔検出の枠を、髪・耳・あごの下まで入るように広げた範囲。"""
    frame_h, frame_w = frame_shape[:2]
    x1, y1, x2, y2 = face_bbox
    width, height = max(1.0, x2 - x1), max(1.0, y2 - y1)
    fx1, fx2 = x1 - width * 0.45, x2 + width * 0.45
    fy1, fy2 = y1 - height * 0.35, y2 + height * 0.2
    fx1 = max(0, min(int(fx1), frame_w - 1))
    fy1 = max(0, min(int(fy1), frame_h - 1))
    return fx1, fy1, max(fx1 + 1, min(int(fx2), frame_w)), max(fy1 + 1, min(int(fy2), frame_h))


def hide_region(detection: dict, frame_shape) -> tuple[int, int, int, int]:
    """モザイク・黒塗りの範囲。顔が見つかっていれば顔の枠から、なければ姿勢のキーポイントから決める。"""
    estimated = face_region(detection["bbox"], detection.get("keypoints", []), frame_shape)
    face = detection.get("face")
    if face and face.get("bbox"):
        # 別の人の顔を取り違えていると本人の顔が出てしまうので、顔の中心が推定した頭の範囲にあるときだけ使う
        center_x = (face["bbox"][0] + face["bbox"][2]) / 2
        center_y = (face["bbox"][1] + face["bbox"][3]) / 2
        if estimated[0] <= center_x <= estimated[2] and estimated[1] <= center_y <= estimated[3]:
            return face_box_region(face["bbox"], frame_shape)
    return estimated


def blackout(frame: np.ndarray, region) -> None:
    x1, y1, x2, y2 = region
    frame[y1:y2, x1:x2] = 0


def mosaic(frame: np.ndarray, region, blocks: int = 14) -> None:
    x1, y1, x2, y2 = region
    roi = frame[y1:y2, x1:x2]
    if roi.size == 0:
        return
    small = cv2.resize(roi, (max(1, (x2 - x1) // max(1, blocks)), max(1, (y2 - y1) // max(1, blocks))),
                       interpolation=cv2.INTER_LINEAR)
    frame[y1:y2, x1:x2] = cv2.resize(small, (x2 - x1, y2 - y1), interpolation=cv2.INTER_NEAREST)


class Anonymizer:
    """Applies each person's setting to frames; face models are loaded only when a face is swapped."""

    def __init__(self, track_configs: dict[str, dict], models_dir: Path, device: str, swap: SwapSettings,
                 progress: Progress = None, warn: Warn = None, faces_detected: bool = False):
        self.configs = {str(key): value for key, value in track_configs.items()}
        self.models_dir, self.device, self.swap = Path(models_dir), device, swap
        self.progress, self.warn = progress, warn
        self.engine = None
        self.faces_detected = faces_detected  # True なら解析時に見つけた顔を使い、ここでは検出しない
        self.stats = {"swapped": 0, "not_found": 0, "not_frontal": 0}

    def _engine(self):
        if self.engine is None:
            from .faces import FaceEngine, execution_name

            report(self.progress, 0.0, "Loading the face models")
            where = execution_name(self.device)
            if self.device != "cpu" and where == "CPU" and self.warn:
                self.warn(f"Face swap runs on the CPU: ONNX Runtime cannot use {self.device}.")

            def downloading(value):
                report(self.progress, 0.0, "Downloading face models {percent}%", percent=round(value * 100))
            self.engine = FaceEngine(self.models_dir, self.device, self.swap.model, self.swap.model_path,
                                     self.swap.detect_size, downloading)
        return self.engine

    def prepare(self) -> None:
        """Load the face models and the face images' identities before the first frame."""
        assets = {config.get("face_asset") for config in self.configs.values() if config.get("mode") == "face_swap"}
        assets.discard(None)
        if assets:
            engine = self._engine()
            for asset in assets:
                engine.source_embedding(Path(asset))

    def apply(self, frame: np.ndarray, detections: list[dict]) -> None:
        swaps = [d for d in detections
                 if self.configs.get(str(d["track_id"]), {}).get("mode") == "face_swap"
                 and self.configs[str(d["track_id"])].get("face_asset")]
        faces = {}
        if swaps and self.faces_detected:
            from .faces import Face

            faces = {id(d): Face(bbox=np.asarray(d["face"]["bbox"], np.float32), score=float(d["face"]["score"]),
                                 kps=np.asarray(d["face"]["kps"], np.float32))
                     for d in detections if d.get("face")}
        elif swaps:  # 顔を持たない古い解析結果
            from .faces import assign_faces

            engine = self._engine()
            found = engine.detector.detect(frame)
            matched = assign_faces(found, detections)
            faces = {id(detections[index]): face for index, face in matched.items()}
        for detection in detections:
            config = self.configs.get(str(detection["track_id"]), {})
            mode = config.get("mode", "none")
            if mode == "none":
                continue
            region = hide_region(detection, frame.shape)
            if mode == "mosaic":
                mosaic(frame, region, int(config.get("mosaic_blocks", 14)))
            elif mode == "blackout":
                blackout(frame, region)
            elif mode == "face_swap":
                face = faces.get(id(detection))
                if face is None or not config.get("face_asset"):
                    self.stats["not_found"] += 1
                    blackout(frame, region)
                    continue
                limits = self.swap.max_yaw, self.swap.max_pitch
                yaw, pitch = face.pose(frame.shape) if any(v is not None for v in limits) else (0.0, 0.0)
                if (limits[0] is not None and abs(yaw) > limits[0]) or (limits[1] is not None and abs(pitch) > limits[1]):
                    self.stats["not_frontal"] += 1
                    blackout(frame, region)
                    continue
                engine = self._engine()
                try:
                    engine.swapper.swap(frame, face, engine.source_embedding(Path(config["face_asset"])))
                    self.stats["swapped"] += 1
                except ValueError:
                    self.stats["not_found"] += 1
                    blackout(frame, region)


def numbered(path: Path) -> Path:
    if not path.exists():
        return path
    index = 2
    while (candidate := path.with_name(f"{path.stem}{index}{path.suffix}")).exists():
        index += 1
    return candidate


def output_path(output_dir: Path, source: Path, suffix: str) -> Path:
    return numbered(Path(output_dir) / f"{source.stem}_anonymized{suffix}")


def has_audio(path: Path) -> bool:
    result = subprocess.run([ffmpeg_exe(), "-hide_banner", "-i", str(path)], capture_output=True, text=True)
    return " Audio:" in result.stderr


def encode(rendered: Path, source: Path, target: Path, fps: float, audio: str, start: float = 0.0,
           duration: float | None = None, semitones: float | None = None) -> float | None:
    """H.264 の動画（どのブラウザでも再生できる）に、元の音声の start から duration 秒を付ける。
    音声はそのまま・ピッチ変更・削除のどれか。ピッチ変更では semitones 半音だけ声の高さを変え、
    変えた量を返す。"""
    command = [ffmpeg_exe(), "-y", "-hide_banner", "-loglevel", "error", "-i", str(rendered)]
    with_audio = audio != "remove" and has_audio(source)
    if with_audio:
        if start:
            command += ["-ss", f"{start:.3f}"]
        if duration:
            command += ["-t", f"{duration:.3f}"]
        command += ["-i", str(source)]
        if audio == "shift":
            if not semitones:
                raise ValueError("Choose how far to shift the voice.")
            ratio = 2 ** (semitones / 12)
            command += ["-filter_complex", f"[1:a]aresample=44100,asetrate=44100*{ratio:.6f},"
                                           f"aresample=44100,atempo={1 / ratio:.6f}[a]", "-map", "0:v:0", "-map", "[a]"]
        else:
            command += ["-map", "0:v:0", "-map", "1:a:0?"]
        command += ["-c:a", "aac", "-b:a", "192k"]
    # The MJPEG intermediate is full range; convert to the limited range players expect.
    if with_audio:
        command += ["-shortest"]
    command += ["-vf", "scale=in_range=pc:out_range=tv,format=yuv420p", "-color_range", "tv",
                "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                "-movflags", "+faststart", str(target)]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError("FFmpeg could not encode the video: " + result.stderr.strip()[-400:])
    return semitones if with_audio and audio == "shift" else None


def export(analysis_path: Path, track_configs: dict[str, dict], output_dir: Path, models_dir: Path,
           device: str, swap: SwapSettings, audio: str = "keep", progress: Progress = None,
           warn: Warn = None, fps: float | None = None, line_drawing: bool = False,
           line_style: str = DEFAULT_LINE_STYLE, line_background: bool = False,
           pitch: float | None = None) -> tuple[Path, dict]:
    """匿名化した動画か画像を書き出す。そのパスと、入れ替え・黒塗りの回数を返す。

    動画は解析した範囲だけを、fps（解析の fps 以下）で書き出す。出力に使うのは匿名化したフレームだけ。
    line_drawing なら、人物ごとの匿名化のあとで全体を白地に黒い線の線画にする（line_style は LINE_STYLES のどれか）。
    学習済みモデルの線画は人物の周りだけを描き、line_background なら背景も描く。
    audio が shift なら、声の高さを pitch 半音だけ変える。変えた量は stats の pitch_semitones。
    """
    analysis = load_analysis(analysis_path)
    source = Path(analysis["media"]["path"])

    def stage(start, span):
        def inner(value, message, params):
            report(progress, start + span * value, message, **params)
        return inner

    anonymizer = Anonymizer(track_configs, models_dir, device, swap, stage(0.0, 0.05), warn,
                            bool(analysis.get("faces_detected")))
    anonymizer.prepare()
    anonymizer.progress = progress
    lines = None
    if line_drawing:
        if line_style not in LINE_STYLES:
            raise ValueError("Unknown line drawing style.")
        line_device = device
        if line_style != "canny":
            line_device = resolve_torch_device(device)
            if line_device == "cpu" and warn:
                warn("The line drawing runs on the CPU, which can take a long time.")
            report(progress, 0.0, "Loading the line drawing model")
        lines = LineArt(line_style, models_dir, line_device, lambda value: report(
            progress, 0.0, "Downloading the line drawing model {percent}%", percent=round(value * 100)),
            background=line_background)
        lines.prepare()

    if analysis["media"]["kind"] == "image":
        frame = cv2.imread(str(source), cv2.IMREAD_COLOR)
        if frame is None:
            raise RuntimeError(f"Could not open image: {source}")
        detections = analysis["frames"][0]["detections"]
        anonymizer.apply(frame, detections)
        if lines is not None:
            lines.apply(frame, detections)
        suffix = source.suffix.lower() if source.suffix.lower() in IMAGE_SUFFIXES else ".png"
        target = output_path(output_dir, source, suffix)
        target.parent.mkdir(parents=True, exist_ok=True)
        if not cv2.imwrite(str(target), frame):
            raise RuntimeError(f"Could not save image: {target}")
        report(progress, 1.0, "Anonymization complete")
        return target, anonymizer.stats

    info = analysis["media"]
    source_fps = info["fps"] or 30.0
    frames = analysis["frames"]
    for payload in frames:  # 範囲や fps を持たない古い解析結果にも対応する
        payload.setdefault("time", payload["frame_index"] / source_fps)
    analysis_fps = info.get("analysis_fps") or source_fps
    span = info.get("range") or {"start": 0.0, "end": (frames[-1]["frame_index"] + 1) / source_fps}
    # 匿名化の fps は元の fps まで。解析の fps より高いときは、間のフレームの人物と顔の位置を補間する
    out_fps = min(float(fps), source_fps) if fps else analysis_fps
    first, last = frame_span(info, span["start"], span["end"])
    chosen = pick_frames(source_fps, first, last, out_fps)
    analyzed = [payload["frame_index"] for payload in frames]
    duration = (last - first + 1) / source_fps
    total = len(chosen)
    size = (int(info["width"]), int(info["height"]))
    target = output_path(output_dir, source, ".mp4")
    target.parent.mkdir(parents=True, exist_ok=True)
    handle, rendered = tempfile.mkstemp(prefix="camo_", suffix=".avi", dir=analysis_path.parent)
    os.close(handle)
    rendered = Path(rendered)
    # Lossless intermediate (MJPEG at top quality is fast and small enough), encoded once to H.264.
    writer = cv2.VideoWriter(str(rendered), cv2.VideoWriter_fourcc(*"MJPG"), out_fps, size)
    writer.set(cv2.VIDEOWRITER_PROP_QUALITY, 100)
    reader = FrameReader(source)
    try:
        for done, frame_index in enumerate(chosen, 1):
            payload = detections_at(frames, analyzed, frame_index)
            frame = reader.read(frame_index)
            if frame is None:
                break
            if payload.get("raw_detection_count", len(payload["detections"])) == 0:
                frame[:] = 0  # 誰も検出されなかったフレームは、念のため全体を隠す
            else:
                anonymizer.apply(frame, payload["detections"])
            if lines is not None:
                lines.apply(frame, payload["detections"])
            writer.write(frame)
            report(progress, 0.05 + 0.85 * done / total, "Anonymizing frames {done}/{total}", done=done, total=total)
        reader.release()
        writer.release()
        report(progress, 0.92, "Encoding the video")
        shifted = encode(rendered, source, target, out_fps, audio, span["start"], duration, pitch)
        if shifted is not None:
            anonymizer.stats["pitch_semitones"] = round(shifted, 2)
    finally:
        reader.release()
        writer.release()
        rendered.unlink(missing_ok=True)
    report(progress, 1.0, "Anonymization complete")
    return target, anonymizer.stats
