"""Face detection (SCRFD), identity embedding (ArcFace) and face swapping (HyperSwap, InSwapper).

Everything runs through ONNX Runtime: CUDA on NVIDIA GPUs, Core ML on Apple silicon (models are given
fixed input shapes first, as Core ML needs them), otherwise the CPU. Per video frame only the detector
and the swapper run; the ArcFace embedding is computed once per face image.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sys

import cv2
import numpy as np

from .models import FACE_DETECTOR, FACE_EMBEDDER, model_file, preload_onnxruntime_gpu, swap_weights

# Five-point template of ArcFace (left eye, right eye, nose, left and right mouth corner) in a 112 px crop.
ARCFACE_112 = np.array([[38.2946, 51.6963], [73.5318, 51.5014], [56.0252, 71.7366],
                        [41.5493, 92.3655], [70.7299, 92.2041]], dtype=np.float32)
# The same template normalized to the unit square, as used by the swap models.
SWAP_TEMPLATE = np.array([[0.36167656, 0.40387734], [0.63696719, 0.40235469], [0.50019687, 0.56044219],
                          [0.38710391, 0.72160547], [0.61507734, 0.72034453]], dtype=np.float32)
# Generic 3D positions (mm; x right, y down, z away from the camera) of the same five points,
# for head pose from the detector's keypoints.
FACE_3D = np.array([[-32.0, -33.0, 26.0], [32.0, -33.0, 26.0], [0.0, 0.0, 0.0],
                    [-26.0, 30.0, 22.0], [26.0, 30.0, 22.0]], dtype=np.float64)


def _import_onnx():
    try:
        import onnx
        return onnx
    except Exception:
        return None


def coreml_available(device: str) -> bool:
    if device != "mps" or sys.platform != "darwin" or _import_onnx() is None:
        return False
    import onnxruntime as ort
    return "CoreMLExecutionProvider" in ort.get_available_providers()


def cuda_available() -> bool:
    import onnxruntime as ort
    return "CUDAExecutionProvider" in ort.get_available_providers()


def execution_name(device: str) -> str:
    """Where face models will run for this device choice: CUDA:n, Core ML or CPU."""
    if device.isdigit() and cuda_available():
        return f"CUDA:{device}"
    if coreml_available(device):
        return "Core ML"
    return "CPU"


def make_session(path: Path, device: str, shapes: dict[str | int, tuple[int, ...]] | None = None):
    """An ONNX Runtime session on the chosen device.

    `shapes` fixes input sizes for Core ML, keyed by input name or position."""
    import onnxruntime as ort

    ort.set_default_logger_severity(3)
    options = ort.SessionOptions()
    options.log_severity_level = 3
    if device.isdigit() and cuda_available():
        preload_onnxruntime_gpu()
        providers = [("CUDAExecutionProvider", {"device_id": int(device)}), "CPUExecutionProvider"]
        return ort.InferenceSession(str(path), sess_options=options, providers=providers)
    if coreml_available(device):
        try:
            onnx = _import_onnx()
            model = onnx.load(str(path))
            if shapes:
                for position, graph_input in enumerate(model.graph.input):
                    shape = shapes.get(graph_input.name, shapes.get(position))
                    if shape:
                        dims = graph_input.type.tensor_type.shape.dim
                        for dim, size in zip(dims, shape):
                            dim.ClearField("dim_param")
                            dim.dim_value = size
                del model.graph.value_info[:]
                for output in model.graph.output:
                    output.type.tensor_type.ClearField("shape")
                model = onnx.shape_inference.infer_shapes(model)
            provider = ("CoreMLExecutionProvider", {"ModelFormat": "MLProgram", "MLComputeUnits": "ALL",
                                                    "RequireStaticInputShapes": "1"})
            return ort.InferenceSession(model.SerializeToString(), sess_options=options,
                                        providers=[provider, "CPUExecutionProvider"])
        except Exception as error:
            print(f"{Path(path).name} could not run through Core ML ({error}); using the CPU.", flush=True)
    return ort.InferenceSession(str(path), sess_options=options, providers=["CPUExecutionProvider"])


@dataclass
class Face:
    bbox: np.ndarray        # x1, y1, x2, y2
    score: float
    kps: np.ndarray         # 5 x 2: left eye, right eye, nose, left mouth, right mouth

    def pose(self, frame_shape) -> tuple[float, float]:
        return head_pose(self.kps, frame_shape)


class SCRFD:
    """SCRFD face detector with box and five-keypoint heads (as in EAGLE)."""

    strides = (8, 16, 32)
    num_anchors = 2

    def __init__(self, path: Path, device: str, max_size: int = 1280, nms_thresh: float = 0.4):
        self.path, self.device = Path(path), device
        self.max_size, self.nms_thresh = int(max_size), float(nms_thresh)
        self.sessions: dict[tuple[int, int], object] = {}
        self.per_size = coreml_available(device)  # Core ML: one session per input size
        self.session = None if self.per_size else make_session(self.path, device)
        self._centers: dict[tuple[int, int, int], np.ndarray] = {}

    def _session(self, height: int, width: int):
        if not self.per_size:
            return self.session
        key = (height, width)
        if key not in self.sessions:
            self.sessions[key] = make_session(self.path, self.device, {0: (1, 3, height, width)})
        return self.sessions[key]

    def _anchor_centers(self, height: int, width: int, stride: int) -> np.ndarray:
        key = (height, width, stride)
        if key not in self._centers:
            grid = np.stack(np.mgrid[:height, :width][::-1], axis=-1).astype(np.float32)
            self._centers[key] = np.repeat((grid * stride).reshape(-1, 2), self.num_anchors, axis=0)
        return self._centers[key]

    def detect(self, frame: np.ndarray, score_thresh: float = 0.5) -> list[Face]:
        height, width = frame.shape[:2]
        scale = min(1.0, self.max_size / float(max(height, width)))
        resized_w, resized_h = max(32, round(width * scale)), max(32, round(height * scale))
        input_w, input_h = (resized_w + 31) // 32 * 32, (resized_h + 31) // 32 * 32
        padded = np.zeros((input_h, input_w, 3), dtype=np.uint8)
        padded[:resized_h, :resized_w] = cv2.resize(frame, (resized_w, resized_h)) if scale != 1.0 else frame
        blob = cv2.dnn.blobFromImage(padded, 1.0 / 128.0, (input_w, input_h), (127.5,) * 3, swapRB=True)
        session = self._session(input_h, input_w)
        outputs = session.run(None, {session.get_inputs()[0].name: blob})

        count = len(self.strides)
        scores, boxes, points = [], [], []
        for index, stride in enumerate(self.strides):
            score = outputs[index].reshape(-1)
            keep = np.where(score >= score_thresh)[0]
            if keep.size == 0:
                continue
            centers = self._anchor_centers(input_h // stride, input_w // stride, stride)[keep]
            distance = outputs[index + count].reshape(-1, 4)[keep] * stride
            boxes.append(np.concatenate([centers - distance[:, :2], centers + distance[:, 2:]], axis=1))
            kps = outputs[index + count * 2].reshape(-1, 10)[keep] * stride
            points.append(kps.reshape(-1, 5, 2) + centers[:, None, :])
            scores.append(score[keep])
        if not scores:
            return []
        scores = np.concatenate(scores)
        boxes = np.concatenate(boxes) / scale
        points = np.concatenate(points) / scale
        rects = [[float(x1), float(y1), float(x2 - x1), float(y2 - y1)] for x1, y1, x2, y2 in boxes]
        keep = np.array(cv2.dnn.NMSBoxes(rects, scores.astype(float).tolist(), float(score_thresh),
                                         self.nms_thresh), dtype=int).reshape(-1)
        return [Face(boxes[i], float(scores[i]), points[i]) for i in keep[np.argsort(-scores[keep])]]


def head_pose(kps: np.ndarray, frame_shape) -> tuple[float, float]:
    """Yaw and pitch in degrees (0, 0 = facing the camera) from the five detector keypoints."""
    height, width = frame_shape[:2]
    focal = float(max(height, width))
    camera = np.array([[focal, 0, width / 2], [0, focal, height / 2], [0, 0, 1]], dtype=np.float64)
    ok, rvec, _ = cv2.solvePnP(FACE_3D, kps.astype(np.float64), camera, None, flags=cv2.SOLVEPNP_EPNP)
    if not ok:
        return 90.0, 90.0
    rotation, _ = cv2.Rodrigues(rvec)
    pitch = float(np.degrees(np.arctan2(-rotation[2, 1], rotation[2, 2])))
    yaw = float(np.degrees(np.arcsin(np.clip(rotation[2, 0], -1, 1))))
    pitch = (pitch + 180) % 360 - 180
    return yaw, pitch


def assign_faces(faces: list[Face], people: list[dict]) -> dict[int, Face]:
    """Match detected faces to people (EAGLE's rule).

    A face is a candidate for a person when at least 90% of it lies inside the person box and its
    center is within half its diagonal of the person's head-keypoint center; candidates are assigned
    greedily by that distance. Returns {index in people: face}."""
    candidates = []
    for person_index, person in enumerate(people):
        px1, py1, px2, py2 = person["bbox"]
        head = [(x, y) for x, y, conf in (person.get("keypoints") or [])[:5] if conf >= 0.3 and x > 0 and y > 0]
        for face_index, face in enumerate(faces):
            fx1, fy1, fx2, fy2 = face.bbox
            area = max((fx2 - fx1) * (fy2 - fy1), 1.0)
            inter = max(0.0, min(fx2, px2) - max(fx1, px1)) * max(0.0, min(fy2, py2) - max(fy1, py1))
            if inter / area < 0.9:
                continue
            cx, cy = (fx1 + fx2) / 2, (fy1 + fy2) / 2
            if head:
                hx, hy = np.mean(head, axis=0)
                distance = float(np.hypot(hx - cx, hy - cy))
                if distance > max(float(np.hypot(fx2 - fx1, fy2 - fy1)) * 0.5, 1.0):
                    continue
            else:
                distance = float(np.hypot((px1 + px2) / 2 - cx, py1 - cy)) + 1e6  # last resort
            candidates.append((distance, person_index, face_index))
    matched, used = {}, set()
    for _, person_index, face_index in sorted(candidates):
        if person_index not in matched and face_index not in used:
            matched[person_index] = faces[face_index]
            used.add(face_index)
    return matched


class ArcFace:
    def __init__(self, path: Path, device: str):
        self.session = make_session(path, device, {0: (1, 3, 112, 112)})

    def embed(self, image: np.ndarray, face: Face) -> np.ndarray:
        affine = cv2.estimateAffinePartial2D(face.kps.astype(np.float32), ARCFACE_112, method=cv2.LMEDS)[0]
        crop = cv2.warpAffine(image, affine, (112, 112), borderValue=0.0)
        blob = cv2.dnn.blobFromImage(crop, 1.0 / 127.5, (112, 112), (127.5,) * 3, swapRB=True)
        session = self.session
        vector = session.run(None, {session.get_inputs()[0].name: blob})[0][0]
        return (vector / np.linalg.norm(vector)).astype(np.float32)


class Swapper:
    """A swap model that replaces the identity of an aligned face crop."""

    def __init__(self, name: str, path: Path, device: str):
        self.name = name
        self.crop_size = 128 if name == "inswapper_128" else 256
        self.uses_mask = name != "inswapper_128"
        self.emap = None
        if name == "inswapper_128":
            onnx = _import_onnx()
            if onnx is None:
                raise RuntimeError("InSwapper needs the onnx package.")
            from onnx import numpy_helper
            self.emap = numpy_helper.to_array(onnx.load(str(path)).graph.initializer[-1])
            self.session = make_session(path, device, {"target": (1, 3, 128, 128), "source": (1, 512)})
        else:
            self.session = make_session(path, device, {"source": (1, 512), "target": (1, 3, 256, 256)})
        self.inputs = [item.name for item in self.session.get_inputs()]

    def run(self, crop: np.ndarray, embedding: np.ndarray) -> tuple[np.ndarray, np.ndarray | None]:
        if self.emap is not None:
            blob = cv2.dnn.blobFromImage(crop, 1.0 / 255.0, (128, 128), (0, 0, 0), swapRB=True)
            latent = embedding.reshape(1, -1) @ self.emap
            latent /= np.linalg.norm(latent)
            feeds = {"target": blob, "source": latent.astype(np.float32)}
            output = self.session.run(None, {name: feeds[name] for name in self.inputs})[0][0]
            return (output.transpose(1, 2, 0).clip(0, 1)[:, :, ::-1] * 255).astype(np.uint8), None
        target = (crop[:, :, ::-1].astype(np.float32) / 255.0 - 0.5) / 0.5
        feeds = {"source": embedding.reshape(1, -1), "target": target.transpose(2, 0, 1)[None]}
        outputs = self.session.run(None, {name: feeds[name] for name in self.inputs})
        image = ((outputs[0][0].transpose(1, 2, 0) * 0.5 + 0.5).clip(0, 1)[:, :, ::-1] * 255).astype(np.uint8)
        return image, outputs[1][0, 0].astype(np.float32).clip(0, 1)

    def _blend_mask(self, model_mask: np.ndarray | None) -> np.ndarray:
        size = self.crop_size
        mask = np.zeros((size, size), dtype=np.float32)
        margin = max(4, round(size * 0.05))
        mask[margin:-margin, margin:-margin] = 1.0
        blur = max(5, round(size * 0.12)) | 1
        mask = cv2.GaussianBlur(mask, (blur, blur), 0)
        if model_mask is not None:
            mask *= cv2.GaussianBlur(cv2.resize(model_mask, (size, size)).clip(0, 1), (15, 15), 0)
        return mask.clip(0, 1)

    def swap(self, frame: np.ndarray, face: Face, embedding: np.ndarray) -> None:
        """Replace the face in `frame` (in place)."""
        size = self.crop_size
        affine = cv2.estimateAffinePartial2D(face.kps.astype(np.float32), SWAP_TEMPLATE * size,
                                             method=cv2.RANSAC, ransacReprojThreshold=100)[0]
        if affine is None:
            raise ValueError("Could not align the face.")
        crop = cv2.warpAffine(frame, affine, (size, size), borderMode=cv2.BORDER_REPLICATE, flags=cv2.INTER_AREA)
        swapped, model_mask = self.run(crop, embedding)
        mask = self._blend_mask(model_mask)
        # Paste back only within the face's bounding region, for speed on large frames.
        inverse = cv2.invertAffineTransform(affine)
        corners = cv2.transform(np.array([[[0, 0], [size, 0], [0, size], [size, size]]], np.float32), inverse)[0]
        height, width = frame.shape[:2]
        x1, y1 = np.floor(corners.min(axis=0)).astype(int).clip(0, [width, height])
        x2, y2 = np.ceil(corners.max(axis=0)).astype(int).clip(0, [width, height])
        if x2 <= x1 or y2 <= y1:
            return
        shift = inverse.copy()
        shift[:, 2] -= (x1, y1)
        region = frame[y1:y2, x1:x2]
        pasted = cv2.warpAffine(swapped, shift, (x2 - x1, y2 - y1), borderMode=cv2.BORDER_REPLICATE)
        alpha = cv2.warpAffine(mask, shift, (x2 - x1, y2 - y1)).clip(0, 1)[..., None]
        region[:] = (pasted.astype(np.float32) * alpha + region.astype(np.float32) * (1 - alpha)).astype(np.uint8)


class FaceEngine:
    """The face models for one export: detector, embedder (face images only) and swapper."""

    def __init__(self, models_dir: Path, device: str, swap_model: str, swap_path: Path | None = None,
                 detect_size: int = 1280, progress=None):
        self.device = device
        detector = model_file(models_dir, *FACE_DETECTOR, progress)
        self.detector = SCRFD(detector, device, max_size=detect_size)
        self._embedder_path = model_file(models_dir, *FACE_EMBEDDER, progress)
        self._embedder = None
        self._detector_for_images = None
        path = Path(swap_path).expanduser() if swap_path else swap_weights(swap_model, models_dir, progress)
        if not path.is_file():
            raise FileNotFoundError(f"Face swap model was not found: {path}")
        self.swapper = Swapper(swap_model, path, device)
        self.embeddings: dict[str, np.ndarray] = {}

    def source_embedding(self, image_path: Path) -> np.ndarray:
        """Identity of the largest face in a face image (cached per image)."""
        key = str(image_path)
        if key not in self.embeddings:
            image = cv2.imread(str(image_path))
            if image is None:
                raise RuntimeError(f"Could not read face image: {image_path}")
            if self._embedder is None:
                # Face images are few: run on the CPU so as not to build Core ML sessions for their sizes.
                self._embedder = ArcFace(self._embedder_path, self.device if self.device != "mps" else "cpu")
                self._detector_for_images = SCRFD(self.detector.path, self.device if self.device != "mps" else "cpu",
                                                  max_size=640)
            # 画像いっぱいに写った大きな顔は検出器が見落としやすいので、周りに余白を足した版でも探し、
            # いちばん大きい顔の検出スコアが高い方を使う。
            height, width = image.shape[:2]
            top, left = height // 4, width // 4
            padded = cv2.copyMakeBorder(image, top, top, left, left, cv2.BORDER_CONSTANT, value=(255, 255, 255))
            best = None
            for candidate in (image, padded):
                faces = self._detector_for_images.detect(candidate)
                if faces:
                    face = max(faces, key=lambda item: (item.bbox[2] - item.bbox[0]) * (item.bbox[3] - item.bbox[1]))
                    if best is None or face.score > best[1].score:
                        best = (candidate, face)
            if best is None:
                raise RuntimeError(f"No face was found in the face image: {Path(image_path).name}")
            self.embeddings[key] = self._embedder.embed(*best)
        return self.embeddings[key]
