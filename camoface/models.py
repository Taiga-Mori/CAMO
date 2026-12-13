"""Where CAMO keeps its data, and the model files it downloads on first use."""
from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path
from typing import Callable

os.environ.setdefault("YOLO_AUTOINSTALL", "false")
os.environ.setdefault("PYTORCH_ENABLE_MPS_FALLBACK", "1")


def default_data_dir() -> Path:
    """Models, uploads and caches (CAMO_HOME overrides)."""
    if os.environ.get("CAMO_HOME"):
        return Path(os.environ["CAMO_HOME"]).expanduser()
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "CAMO"
    if os.name == "nt":
        return Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local") / "CAMO"
    return Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share") / "camo"


# YOLO26 pose models, fastest to most accurate.
POSE_MODELS = {"n": "yolo26n-pose.pt", "s": "yolo26s-pose.pt", "m": "yolo26m-pose.pt",
               "l": "yolo26l-pose.pt", "x": "yolo26x-pose.pt"}
POSE_RELEASE = "https://github.com/ultralytics/assets/releases/download/v8.4.0/"

FACEFUSION = "https://github.com/facefusion/facefusion-assets/releases/download/"
# SCRFD-10G with keypoints (InsightFace buffalo_l det_10g) and the ArcFace w600k_r50 embedder.
FACE_DETECTOR = ("det_10g.onnx", FACEFUSION + "models-3.0.0/retinaface_10g.onnx")
FACE_EMBEDDER = ("w600k_r50.onnx", FACEFUSION + "models-3.0.0/arcface_w600k_r50.onnx")
SWAP_MODELS = {
    "hyperswap_1a_256": FACEFUSION + "models-3.3.0/hyperswap_1a_256.onnx",
    "hyperswap_1b_256": FACEFUSION + "models-3.3.0/hyperswap_1b_256.onnx",
    "hyperswap_1c_256": FACEFUSION + "models-3.3.0/hyperswap_1c_256.onnx",
    "inswapper_128": FACEFUSION + "models-3.0.0/inswapper_128.onnx",
}
DEFAULT_SWAP_MODEL = "hyperswap_1a_256"

Progress = Callable[[float], None] | None


def tls_context():
    """TLS settings that trust the certifi CA bundle (packaged apps cannot find the system store)."""
    import ssl

    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        return ssl.create_default_context()


def download(url: str, path: Path, progress: Progress = None) -> Path:
    """Download url to path atomically (via a temporary file next to it)."""
    import urllib.request

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".download")
    request = urllib.request.Request(url, headers={"User-Agent": "CAMO"})
    try:
        with urllib.request.urlopen(request, context=tls_context(), timeout=60) as response, \
                open(temporary, "wb") as stream:
            total = int(response.headers.get("Content-Length") or 0)
            done = 0
            while block := response.read(1024 * 1024):
                stream.write(block)
                done += len(block)
                if progress and total:
                    progress(done / total)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    return path


def model_file(folder: Path, name: str, url: str, progress: Progress = None) -> Path:
    path = Path(folder) / name
    if not path.is_file():
        download(url, path, progress)
    return path


def pose_weights(size: str, folder: Path, progress: Progress = None) -> Path:
    """Path to the YOLO26 pose weights of this size, downloading them on first use."""
    if size not in POSE_MODELS:
        raise ValueError("Unknown pose model.")
    return model_file(folder, POSE_MODELS[size], POSE_RELEASE + POSE_MODELS[size] + "?download=1", progress)


def swap_weights(name: str, folder: Path, progress: Progress = None) -> Path:
    if name not in SWAP_MODELS:
        raise ValueError(f"Unknown face swap model: {name}")
    return model_file(folder, f"{name}.onnx", SWAP_MODELS[name], progress)


# 顔入れ替え用の参照顔（Qwen-Image-2.1 で生成、研究用途のみ）。初回起動時にダウンロードして展開する。
# Hugging Face のデータセット Taiga-Mori/diverse-synthetic-faces に置いた zip を取得する。環境変数 CAMO_FACES_URL で差し替えられ、空にすると取得しない。
FACES_VERSION = "v1"
FACES_URL = "https://huggingface.co/datasets/Taiga-Mori/diverse-synthetic-faces/resolve/main/archives/faces-v1.zip"
FACES_SHA256 = "f3fe801992ed496129511ee0d95acdf859d3a31f9fddae3072b30a4fb0eb5d15"
FACE_IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp"}


def faces_url() -> str:
    return os.environ.get("CAMO_FACES_URL", FACES_URL)


def generated_faces_dir(folder: Path) -> Path:
    """展開済みの参照顔のフォルダ（まだ無いこともある）。"""
    return Path(folder) / FACES_VERSION


def ensure_faces(folder: Path, progress: Progress = None) -> Path | None:
    """参照顔をダウンロードして folder/<版> に展開する。済んでいれば何もしない。URL が無ければ None。"""
    import hashlib
    import zipfile

    target = generated_faces_dir(folder)
    if (target / ".complete").is_file():
        return target
    url = faces_url()
    if not url:
        return None
    archive = download(url, Path(folder) / f"faces-{FACES_VERSION}.zip", progress)
    try:
        if FACES_SHA256 and url == FACES_URL:
            digest = hashlib.sha256()
            with archive.open("rb") as stream:
                while block := stream.read(1024 * 1024):
                    digest.update(block)
            if digest.hexdigest() != FACES_SHA256:
                raise RuntimeError("The downloaded face images are damaged. Restart CAMO to try again.")
        partial = Path(folder) / f".{FACES_VERSION}.partial"
        shutil.rmtree(partial, ignore_errors=True)
        partial.mkdir(parents=True)
        with zipfile.ZipFile(archive) as bundle:
            for member in bundle.infolist():
                # 画像・説明書き・ライセンスだけを、フォルダ構造を捨ててファイル名で取り出す（zip 内のパスは信用しない）
                name = Path(member.filename).name
                if member.is_dir() or name.startswith(".") or not name:
                    continue
                if Path(name).suffix.lower() not in FACE_IMAGE_SUFFIXES | {".txt", ".jsonl", ".md"} and name != "LICENSE":
                    continue
                with bundle.open(member) as source, open(partial / name, "wb") as sink:
                    shutil.copyfileobj(source, sink)
        (partial / ".complete").write_text(url + "\n")
        shutil.rmtree(target, ignore_errors=True)
        partial.rename(target)
    finally:
        archive.unlink(missing_ok=True)
    return target


def ffmpeg_exe() -> str:
    """FFmpeg on PATH, or the copy bundled with the imageio-ffmpeg package."""
    found = shutil.which("ffmpeg")
    if found:
        return found
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception as error:
        raise RuntimeError("Install FFmpeg (or the imageio-ffmpeg package).") from error


def preload_onnxruntime_gpu() -> None:
    """Load the CUDA and cuDNN libraries (from the torch / nvidia wheels) before ONNX Runtime needs them.

    Without this, onnxruntime-gpu cannot find libcudnn and silently runs every model on the CPU."""
    try:
        import onnxruntime as ort

        if "CUDAExecutionProvider" in ort.get_available_providers() and hasattr(ort, "preload_dlls"):
            import torch  # noqa: F401  (its bundled CUDA libraries are the ones preloaded)
            ort.preload_dlls()
    except Exception:
        pass
