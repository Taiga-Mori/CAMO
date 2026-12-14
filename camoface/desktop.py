"""CAMO as a desktop app: the local server shown in a native window (pywebview).

Run with `camo-app` (pip install "camoface[desktop]") or as the packaged CAMO.app / CAMO.exe.
Closing the window stops the server; CAMO's Exit button closes the window.
`--serve [camo options]` runs only the server (no window); `--self-test FILE` checks a packaged app.
"""
import multiprocessing
import os
import socket
import sys
import threading
import urllib.request


def _free_port():
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def _wait_until_serving(url, timeout=60):
    import time

    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=2):
                return True
        except OSError:
            time.sleep(.1)
    return False


def _unblock_bundled_dlls():
    """Remove the "downloaded from the internet" mark from the packaged app's .NET DLLs.

    Windows copies the mark (the Zone.Identifier stream) of a downloaded zip onto every file
    extracted from it, and .NET Framework then refuses to load those assemblies: pywebview
    fails with "Failed to resolve Python.Runtime.Loader.Initialize". Only the app's own files
    are touched; a file that cannot be changed is left as it is.
    """
    if sys.platform != "win32" or not getattr(sys, "frozen", False):
        return
    bundle = getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    for package in ("pythonnet", "clr_loader", "webview"):
        for folder, _, names in os.walk(os.path.join(bundle, package)):
            for name in names:
                if name.lower().endswith(".dll"):
                    try:
                        os.remove(os.path.join(folder, name) + ":Zone.Identifier")
                    except OSError:
                        pass  # no mark, or no permission to change the file


def self_test(report):
    """Check that a packaged app has everything it needs, without opening a window.

    Writes a JSON report to `report` (packaged Windows apps have no console) and exits
    with status 0 when every check passed."""
    import json
    import subprocess

    results = {}

    def check(name, action):
        try:
            results[name] = {"ok": True, "detail": action()}
        except Exception as error:  # report every failure, keep checking the rest
            results[name] = {"ok": False, "detail": f"{type(error).__name__}: {error}"}

    def torch_ops():
        import torch
        import torchvision

        kept = torchvision.ops.nms(torch.tensor([[0., 0., 10., 10.], [1., 1., 10., 10.]]),
                                   torch.tensor([.9, .8]), .5)
        cuda = f"CUDA {torch.version.cuda}" if torch.version.cuda else "no CUDA"
        return f"torch {torch.__version__} ({cuda}), torchvision {torchvision.__version__}, nms {kept.tolist()}"

    def ultralytics_import():
        import ultralytics
        from ultralytics import YOLO  # noqa: F401
        return ultralytics.__version__

    def onnxruntime_providers():
        import onnx  # noqa: F401  (needed for Core ML and InSwapper)
        import onnxruntime as ort
        return f"{ort.__version__}: {', '.join(ort.get_available_providers())}"

    def ffmpeg():
        from .models import ffmpeg_exe
        output = subprocess.run([ffmpeg_exe(), "-hide_banner", "-encoders"], capture_output=True, text=True, timeout=60)
        if "libx264" not in output.stdout:
            raise RuntimeError("FFmpeg has no H.264 encoder (libx264).")
        return "libx264 available"

    def web_interface():
        from .app import ROOT, STATIC
        missing = [name for name in STATIC.values() if not (ROOT / "static" / name).is_file()]
        if missing:
            raise FileNotFoundError(", ".join(missing))
        return "static files present"

    def window_toolkit():
        import webview
        return webview.__name__

    def https_download():
        # Model downloads must verify certificates inside the packaged app.
        from .models import POSE_MODELS, POSE_RELEASE, tls_context
        request = urllib.request.Request(POSE_RELEASE + POSE_MODELS["n"] + "?download=1",
                                         headers={"User-Agent": "CAMO", "Range": "bytes=0-15"})
        with urllib.request.urlopen(request, context=tls_context(), timeout=60) as response:
            return f"HTTP {response.status}, {len(response.read())} bytes"

    for name, action in [("torch", torch_ops), ("ultralytics", ultralytics_import),
                         ("onnxruntime", onnxruntime_providers), ("ffmpeg", ffmpeg),
                         ("web interface", web_interface), ("pywebview", window_toolkit),
                         ("https download", https_download)]:
        check(name, action)
    passed = all(item["ok"] for item in results.values())
    with open(report, "w", encoding="utf-8") as stream:
        json.dump({"ok": passed, "checks": results}, stream, indent=2)
    raise SystemExit(0 if passed else 1)


def main():
    multiprocessing.freeze_support()  # worker processes of the packaged app start here
    if "--self-test" in sys.argv:
        self_test(sys.argv[sys.argv.index("--self-test") + 1])
    if "--serve" in sys.argv:
        # Server only, no window (remote testing, CI): same options as the `camo` command.
        from . import app
        app.main([value for value in sys.argv[1:] if value != "--serve"], open_browser=False)
        return
    _unblock_bundled_dlls()  # before pywebview loads .NET (Windows)
    import webview

    from . import app

    port = _free_port()
    url = f"http://127.0.0.1:{port}/"
    state = {"server": None, "window": None, "closing": False}
    started = threading.Event()

    def on_ready(server):
        state["server"] = server
        started.set()

    def on_stop():
        # The Exit button stopped the server: close the window too.
        if state["window"] is not None and not state["closing"]:
            state["window"].destroy()

    # Finder may add arguments such as -psn_…; only pass CAMO's own options on.
    extra = [value for value in sys.argv[1:] if not value.startswith("-psn")]
    server_thread = threading.Thread(
        target=app.main, daemon=True,
        kwargs=dict(argv=["--no-browser", "--port", str(port), *extra], open_browser=False,
                    on_ready=on_ready, on_stop=on_stop))
    server_thread.start()
    if not started.wait(120) or not _wait_until_serving(url):
        raise SystemExit("CAMO could not start its local server.")

    webview.settings["ALLOW_DOWNLOADS"] = True  # saving the anonymized video or image
    window = webview.create_window("CAMO", url, width=1440, height=900, min_size=(960, 640))
    state["window"] = window

    def closing():
        state["closing"] = True

    window.events.closed += closing
    # Keep the language and other browser storage between launches.
    webview.start(private_mode=False, storage_path=str(app.WORK / "webview"))

    state["closing"] = True
    if state["server"] is not None:
        threading.Thread(target=state["server"].shutdown, daemon=True).start()
        server_thread.join(5)
    os._exit(0)  # also ends any worker processes


if __name__ == "__main__":
    main()
