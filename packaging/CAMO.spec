# PyInstaller build of the CAMO desktop app.
#   macOS:   pyinstaller packaging/CAMO.spec   -> dist/CAMO.app
#   Windows: pyinstaller packaging/CAMO.spec   -> dist/CAMO/CAMO.exe
# Build in an environment with: pip install ".[desktop]" pyinstaller
import sys
from pathlib import Path

import imageio_ffmpeg
from PyInstaller.utils.hooks import collect_all, collect_data_files

import camoface

here = Path(SPECPATH)
datas, binaries, hiddenimports = [], [], []

# torchvision (native ops such as NMS) and ONNX Runtime (execution providers) need whole packages.
for package in ("torchvision", "onnxruntime", "onnx"):
    package_datas, package_binaries, package_hidden = collect_all(package)
    datas += package_datas
    binaries += package_binaries
    hiddenimports += package_hidden

datas += collect_data_files("ultralytics")   # model and tracker configuration files
datas += collect_data_files("camoface")      # the web interface (static/)
# The bundled FFmpeg executable, kept where imageio-ffmpeg looks for it.
binaries += [(imageio_ffmpeg.get_ffmpeg_exe(), "imageio_ffmpeg/binaries")]
hiddenimports += ["lap", "psutil", "camoface.app", "camoface.pipeline", "camoface.faces",
                  "camoface.models", "camoface.devices"]

a = Analysis(
    [str(here / "CAMO.py")],
    pathex=[str(here.parent)],
    datas=datas,
    binaries=binaries,
    hiddenimports=hiddenimports,
    excludes=["tkinter", "matplotlib.tests", "pytest"],
    noarchive=False,
)
pyz = PYZ(a.pure)
icon = str(here / ("camo.icns" if sys.platform == "darwin" else "camo.ico"))
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="CAMO",
    console=False,
    icon=icon,
)
coll = COLLECT(exe, a.binaries, a.datas, name="CAMO")

if sys.platform == "darwin":
    app = BUNDLE(
        coll,
        name="CAMO.app",
        icon=icon,
        bundle_identifier="io.github.taiga-mori.camo",
        version=camoface.__version__,
        info_plist={
            "CFBundleName": "CAMO",
            "CFBundleDisplayName": "CAMO",
            "CFBundleShortVersionString": camoface.__version__,
            "NSHighResolutionCapable": True,
            "LSMinimumSystemVersion": "12.0",
        },
    )
