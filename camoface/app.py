"""Local HTTP interface for CAMO."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import hashlib
import json
import mimetypes
import os
from pathlib import Path
import re
import shutil
from threading import Lock, Thread
from urllib.parse import quote, unquote, urlsplit
from uuid import uuid4

from . import __version__
from .models import (DEFAULT_SWAP_MODEL, POSE_MODELS, SWAP_MODELS, default_data_dir, ensure_faces, faces_url,
                     generated_faces_dir, pose_weights)
from .pipeline import (IMAGE_SUFFIXES, LINE_STYLES, MODES, VIDEO_SUFFIXES, SwapSettings, TrackingSettings, analyze, probe_video,
                       cache_folder, export, is_image, load_analysis, summary)

ROOT = Path(__file__).resolve().parent  # the package: static files live here
WORK = default_data_dir()
STATIC = {"/": "index.html", "/style.css": "style.css", "/app.js": "app.js", "/i18n.js": "i18n.js",
          "/help.js": "help.js", "/camo-app-icon.png": "camo-app-icon.png"}
FACE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp"}


def face_dirs(extra: list[Path]) -> list[Path]:
    """Face image folders: the user's own (in the data folder) first, then --faces and CAMO_FACES."""
    folders = [WORK / "faces", generated_faces_dir(WORK / "generated-faces"), *extra]
    if os.environ.get("CAMO_FACES"):
        folders += [Path(item).expanduser() for item in os.environ["CAMO_FACES"].split(os.pathsep) if item]
    return folders


def list_faces(folders: list[Path]) -> dict[str, Path]:
    faces: dict[str, Path] = {}
    for folder in folders:
        if folder.is_dir():
            for path in sorted(folder.iterdir()):
                if path.suffix.lower() in FACE_SUFFIXES and not path.name.startswith(".") and path.name not in faces:
                    faces[path.name] = path
    return faces


def number(value, low, high, name):
    value = float(value)
    if not low <= value <= high:
        raise ValueError(f"{name} must be between {low} and {high}.")
    return value


def limit(value, name):
    """顔の向きの上限（度）。空なら制限なし（None）。"""
    return None if value in (None, "") else number(value, 0, 90, name)


def run(args, open_browser=False, on_ready=None, on_stop=None):
    for folder in ("models", "uploads", "outputs", "cache", "faces"):
        (WORK / folder).mkdir(parents=True, exist_ok=True)
    media: dict[str, dict] = {}   # id -> {path, output_dir, analysis}
    files: dict[str, Path] = {}   # id -> served file (thumbnails, outputs)
    jobs: dict[str, dict] = {}
    lock = Lock()
    worker = ThreadPoolExecutor(max_workers=1)
    folders = face_dirs(args.faces or [])
    # 参照顔は初回だけダウンロードする。ジョブ用のワーカーは使わず、別スレッドで進める。
    face_download = {"status": "ready", "progress": 0.0, "error": None}

    def fetch_faces():
        if not faces_url() or (generated_faces_dir(WORK / "generated-faces") / ".complete").is_file():
            return
        face_download.update(status="downloading", progress=0.0, error=None)
        try:
            ensure_faces(WORK / "generated-faces", lambda value: face_download.update(progress=value))
            face_download.update(status="ready", progress=1.0)
        except Exception as error:  # 失敗しても他の機能は使えるようにし、画面に理由を出す
            face_download.update(status="error", error=str(error))

    Thread(target=fetch_faces, daemon=True).start()

    def serve(path: Path) -> str:
        key = uuid4().hex
        files[key] = path
        return f"/file/{key}/{quote(path.name)}"

    def register(path: Path, output_dir: Path) -> dict:
        if not path.is_file():
            raise ValueError(f"File not found: {path}")
        if path.suffix.lower() not in IMAGE_SUFFIXES | VIDEO_SUFFIXES:
            raise ValueError("Choose a video or an image.")
        key = uuid4().hex
        media[key] = {"path": path, "output_dir": output_dir, "analysis": None}
        item = {"id": key, "name": path.name, "path": str(path), "kind": "image" if is_image(path) else "video",
                "url": serve(path), "output_dir": str(output_dir)}
        if not is_image(path):
            info = probe_video(path)
            item.update(fps=info["fps"], duration=info["duration"], total_frames=info["total_frames"])
        return item

    def faces_payload():
        return [{"name": name, "url": f"/face/{quote(name)}"} for name in list_faces(folders)]

    class Cancelled(Exception):
        pass

    def start(target, *values):
        key = uuid4().hex
        job = {"progress": 0, "stage": "Queued", "params": {}, "warnings": []}
        jobs[key] = job

        def progress(value, message, params=None):
            if job.get("cancel"):
                raise Cancelled()
            job.update(progress=value, stage=message, params=params or {})

        def warn(message):
            if message not in job["warnings"]:
                job["warnings"].append(message)

        def body():
            try:
                if job.get("cancel"):
                    raise Cancelled()
                job["result"] = target(progress, warn, *values)
                job["progress"] = 1
            except Cancelled:
                job.update(error="Cancelled", cancelled=True)
            except Exception as error:  # reported to the page
                job["error"] = str(error) or type(error).__name__
        worker.submit(body)
        return key

    def analyze_job(progress, warn, key, model, device, tracking, span):
        item = media[key]
        weights = model if isinstance(model, Path) else pose_weights(
            model, WORK / "models", lambda value: progress(0.0, "Downloading the pose model {percent}%",
                                                           {"percent": round(value * 100)}))
        path = analyze(item["path"], WORK / "cache", weights, tracking, device, progress, warn, **span,
                       models_dir=WORK / "models")
        item["analysis"] = path
        data = summary(load_analysis(path))
        for track in data["tracks"]:
            track["thumbnail"] = serve(Path(track["thumbnail"]))
        return data

    def export_job(progress, warn, key, configs, device, swap, audio, fps, line, pitch):
        item = media[key]
        if item["analysis"] is None:
            raise ValueError("Analyze the people first.")
        target, stats = export(item["analysis"], configs, item["output_dir"], WORK / "models", device, swap,
                               audio, progress, warn, fps=fps, pitch=pitch, **line)
        return {"name": target.name, "path": str(target), "url": serve(target),
                "kind": "image" if is_image(target) else "video", "stats": stats}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *values):
            pass

        def json_response(self, data, status=200):
            body = json.dumps(data, ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def send_page(self):
            """index.html を返す。アイコン URL に中身由来の版を付け、ブラウザに古いファビコンを使わせない。"""
            icon = ROOT / "static" / "camo-app-icon.png"
            version = hashlib.sha1(icon.read_bytes()).hexdigest()[:10]
            body = (ROOT / "static" / "index.html").read_text(encoding="utf-8")
            body = body.replace('"/camo-app-icon.png"', f'"/camo-app-icon.png?v={version}"').encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)

        def send_file(self, path: Path, download=False, revalidate=False):
            size = path.stat().st_size
            start, end = 0, size - 1
            range_header = self.headers.get("Range")
            if range_header:
                match = re.fullmatch(r"bytes=(\d*)-(\d*)", range_header)
                if match and match[1]:
                    start = int(match[1])
                    end = min(end, int(match[2])) if match[2] else end
                elif match and match[2]:
                    start = max(0, size - int(match[2]))
                else:
                    start = size
                if start > end:
                    self.send_response(416)
                    self.send_header("Content-Range", f"bytes */{size}")
                    self.end_headers()
                    return
            self.send_response(206 if range_header else 200)
            self.send_header("Content-Type", mimetypes.guess_type(path)[0] or "application/octet-stream")
            self.send_header("Content-Length", str(end - start + 1))
            self.send_header("Accept-Ranges", "bytes")
            if range_header:
                self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
            if revalidate:
                self.send_header("Cache-Control", "no-cache")
            if download:
                self.send_header("Content-Disposition", f"attachment; filename*=UTF-8''{quote(path.name)}")
            self.end_headers()
            if self.command == "HEAD":
                return
            with path.open("rb") as handle:
                handle.seek(start)
                remaining = end - start + 1
                while remaining:
                    chunk = handle.read(min(remaining, 1024 * 1024))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    remaining -= len(chunk)

        def do_HEAD(self):
            self.do_GET()

        def do_GET(self):
            parsed = urlsplit(self.path)
            route = parsed.path
            parts = route.split("/")
            try:
                if route == "/":
                    self.send_page()
                elif route in STATIC:
                    self.send_file(ROOT / "static" / STATIC[route], revalidate=True)
                elif route == "/api/state":
                    from .devices import detect_compute_devices
                    self.json_response({
                        "version": __version__, "devices": detect_compute_devices(),
                        "pose_models": list(POSE_MODELS), "custom_pose_model": str(args.model) if args.model else None,
                        "swap_models": list(SWAP_MODELS), "default_swap_model": DEFAULT_SWAP_MODEL,
                        "faces": faces_payload(), "data_dir": str(WORK), "faces_dir": str(WORK / "faces"),
                        "face_download": face_download,
                    })
                elif route == "/api/devices":
                    from .devices import detect_compute_devices
                    self.json_response(detect_compute_devices())
                elif route == "/api/faces":
                    self.json_response({"faces": faces_payload(), "face_download": face_download})
                elif len(parts) == 3 and parts[1] == "face":
                    path = list_faces(folders).get(unquote(parts[2]))
                    if path is None:
                        self.send_error(404)
                    else:
                        self.send_file(path)
                elif len(parts) >= 3 and parts[1] == "file" and parts[2] in files:
                    self.send_file(files[parts[2]], download="download=1" in parsed.query)
                elif len(parts) == 4 and parts[1:3] == ["api", "jobs"] and parts[3] in jobs:
                    job = jobs[parts[3]]
                    self.json_response({key: value for key, value in job.items() if key != "cancel"})
                else:
                    self.send_error(404)
            except (BrokenPipeError, ConnectionResetError):
                pass
            except (KeyError, ValueError, OSError) as error:
                self.json_response({"error": str(error)}, status=400)

        def read_json(self, limit=64 * 1024):
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= limit:
                raise ValueError("Invalid request.")
            return json.loads(self.rfile.read(size))

        def receive(self, folder: Path, suffixes: set[str], limit: int) -> Path:
            name = Path(unquote(self.headers.get("X-Filename", ""))).name
            size = int(self.headers.get("Content-Length", 0))
            if Path(name).suffix.lower() not in suffixes or not 0 < size <= limit:
                raise ValueError("This file type or size is not supported.")
            folder.mkdir(parents=True, exist_ok=True)
            path = folder / name
            try:
                with path.open("wb") as handle:
                    remaining = size
                    while remaining:
                        data = self.rfile.read(min(remaining, 1024 * 1024))
                        if not data:
                            raise ValueError("The upload was interrupted.")
                        handle.write(data)
                        remaining -= len(data)
            except Exception:
                path.unlink(missing_ok=True)
                raise
            return path

        def do_POST(self):
            # Browser mutations are same-origin. The server binds to loopback by default.
            if self.headers.get("Sec-Fetch-Site", "same-origin") not in {"same-origin", "none"}:
                self.send_error(403)
                return
            route = self.path
            try:
                cancel = re.fullmatch(r"/api/jobs/(\w+)/cancel", route)
                if cancel:
                    jobs[cancel.group(1)]["cancel"] = True
                    self.json_response({"cancelling": True})
                elif route == "/api/shutdown":
                    self.json_response({"stopping": True})
                    Thread(target=self.server.shutdown, daemon=True).start()
                elif route == "/api/upload":
                    folder = WORK / "uploads" / uuid4().hex
                    try:
                        path = self.receive(folder, IMAGE_SUFFIXES | VIDEO_SUFFIXES, 50 * 1024 ** 3)
                    except Exception:
                        shutil.rmtree(folder, ignore_errors=True)
                        raise
                    self.json_response(register(path, WORK / "outputs"))
                elif route == "/api/open":
                    path = Path(str(self.read_json()["path"]).strip().strip('"')).expanduser().resolve()
                    self.json_response(register(path, path.parent))
                elif route == "/api/faces":
                    path = self.receive(WORK / "faces", FACE_SUFFIXES, 50 * 1024 ** 2)
                    self.json_response({"name": path.name, "faces": faces_payload()})
                elif route == "/api/analyze":
                    options = self.read_json()
                    key = options["id"]
                    if key not in media:
                        raise ValueError("Open the video or image again.")
                    model = options.get("model", "n")
                    if model == "custom" and args.model:
                        model = Path(args.model).expanduser()
                    elif model not in POSE_MODELS:
                        raise ValueError("Unknown pose model.")
                    raw = options.get("tracking") or {}
                    tracking = TrackingSettings(
                        conf=number(raw.get("conf", .25), .01, .99, "Detection confidence"),
                        iou=number(raw.get("iou", .45), .01, .99, "NMS IoU"),
                        imgsz=int(number(raw.get("imgsz", 640), 160, 1920, "Input size")) // 32 * 32,
                        tracker_type="botsort" if raw.get("tracker") == "botsort" else "bytetrack",
                        track_high_thresh=number(raw.get("track_high_thresh", .5), .01, .99, "Track high threshold"),
                        track_low_thresh=number(raw.get("track_low_thresh", .1), .01, .99, "Track low threshold"),
                        new_track_thresh=number(raw.get("new_track_thresh", .6), .01, .99, "New track threshold"),
                        track_buffer=int(number(raw.get("track_buffer", 30), 1, 600, "Track buffer")),
                        match_thresh=number(raw.get("match_thresh", .8), .01, .99, "Match threshold"))
                    # 解析する範囲（秒）と fps。終了が空なら最後まで、fps が空なら元のまま。
                    begin = number(options.get("start") or 0, 0, 10 ** 7, "Start")
                    finish = options.get("end")
                    finish = None if finish in (None, "") else number(finish, 0, 10 ** 7, "End")
                    if finish is not None and finish <= begin:
                        raise ValueError("The end must be after the start.")
                    rate = options.get("fps")
                    rate = None if rate in (None, "") else number(rate, 0.1, 240, "Analysis FPS")
                    span = {"start": begin, "end": finish, "fps": rate,
                            "detect_size": int(number(options.get("detect_size", 1280), 320, 2560, "Face detection size"))}
                    self.json_response({"job": start(analyze_job, key, model, str(options.get("device", "cpu")),
                                                     tracking, span)}, status=202)
                elif route == "/api/export":
                    options = self.read_json(4 * 1024 * 1024)
                    key = options["id"]
                    if key not in media:
                        raise ValueError("Open the video or image again.")
                    faces = list_faces(folders)
                    configs = {}
                    for track_id, config in (options.get("tracks") or {}).items():
                        mode = config.get("mode", "none")
                        if mode not in MODES:
                            raise ValueError("Unknown anonymization mode.")
                        entry = {"mode": mode, "mosaic_blocks": int(number(config.get("mosaic_blocks", 14), 2, 80, "Mosaic"))}
                        if mode == "face_swap":
                            if config.get("face") not in faces:
                                raise ValueError(f"Choose a face for person {track_id}.")
                            entry["face_asset"] = str(faces[config["face"]])
                        configs[str(track_id)] = entry
                    raw = options.get("swap") or {}
                    model = raw.get("model", DEFAULT_SWAP_MODEL)
                    if model not in SWAP_MODELS:
                        raise ValueError("Unknown face swap model.")
                    swap = SwapSettings(model=model, model_path=(raw.get("model_path") or "").strip() or None,
                                        max_yaw=limit(raw.get("max_yaw"), "Max yaw"),
                                        max_pitch=limit(raw.get("max_pitch"), "Max pitch"),
                                        detect_size=int(number(raw.get("detect_size", 1280), 320, 2560, "Face detection size")))
                    audio = options.get("audio", "keep")
                    if audio not in {"keep", "shift", "remove"}:
                        raise ValueError("Unknown audio option.")
                    pitch = options.get("pitch")  # 声の高さを変える量（半音）。shift のときに使う
                    pitch = None if pitch in (None, "") else number(pitch, -12, 12, "Pitch shift")
                    if audio == "shift" and not pitch:
                        raise ValueError("Choose how far to shift the voice.")
                    rate = options.get("fps")
                    rate = None if rate in (None, "") else number(rate, 0.1, 240, "Anonymization FPS")
                    style = options.get("line_style") or "canny"
                    if style not in LINE_STYLES:
                        raise ValueError("Unknown line drawing style.")
                    line = {"line_drawing": bool(options.get("line_drawing")), "line_style": style,
                            "line_background": bool(options.get("line_background"))}
                    self.json_response({"job": start(export_job, key, configs, str(options.get("device", "cpu")),
                                                     swap, audio, rate, line, pitch)}, status=202)
                elif route == "/api/clear-cache":
                    key = self.read_json()["id"]
                    item = media.get(key)
                    if item is not None:
                        shutil.rmtree(cache_folder(WORK / "cache", item["path"]), ignore_errors=True)
                        item["analysis"] = None
                        uploads = WORK / "uploads"
                        if uploads in item["path"].parents:
                            shutil.rmtree(item["path"].parent, ignore_errors=True)
                            media.pop(key)
                    self.json_response({"cleared": True})
                else:
                    self.send_error(404)
            except (ValueError, TypeError, KeyError, OSError, json.JSONDecodeError) as error:
                self.json_response({"error": str(error)}, status=400)

    server = ThreadingHTTPServer((args.host, args.port), Handler)
    url = f"http://{args.host}:{args.port}"
    print(url, flush=True)
    if open_browser:
        import webbrowser
        Thread(target=webbrowser.open, args=(url,), daemon=True).start()
    if on_ready:
        on_ready(server)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        worker.shutdown(cancel_futures=True)
        if on_stop:
            on_stop()


def main(argv=None, open_browser=True, on_ready=None, on_stop=None):
    global WORK
    parser = argparse.ArgumentParser(prog="camo", description="CAMO: anonymize the people in videos and images.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8766)
    parser.add_argument("--data-dir", type=Path, help=f"models, uploads, outputs and caches (default: {default_data_dir()})")
    parser.add_argument("--faces", type=Path, action="append", help="another folder of face images (repeatable)")
    parser.add_argument("--model", type=Path, help="custom YOLO pose weights (offered as 'Custom' in the app)")
    parser.add_argument("--no-browser", action="store_true", help="do not open a browser window")
    args = parser.parse_args(argv)
    WORK = (args.data_dir or default_data_dir()).expanduser().resolve()
    os.environ["YOLO_CONFIG_DIR"] = str(WORK / "ultralytics")
    try:  # let every library verify HTTPS with certifi's CA bundle (needed in the packaged app)
        import certifi
        os.environ.setdefault("SSL_CERT_FILE", certifi.where())
    except ImportError:
        pass
    run(args, open_browser=open_browser and not args.no_browser, on_ready=on_ready, on_stop=on_stop)


def cli():
    main()


if __name__ == "__main__":
    main()
