"""Run CAMO from a source checkout: `python app.py`.

Keeps models, uploads, outputs and caches in this checkout's .work/ folder and does not open a
browser. Installed copies use the `camo` command instead.
"""
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
os.environ.setdefault("CAMO_HOME", str(HERE / ".work"))
# 配布先の URL が決まるまでは、手元で作った zip があればそれを初回ダウンロードの代わりに使う
LOCAL_FACES_ZIP = HERE / "imagegen" / "dist" / "faces-v1.zip"
if LOCAL_FACES_ZIP.is_file():
    os.environ.setdefault("CAMO_FACES_URL", LOCAL_FACES_ZIP.as_uri())

from camoface.app import main  # noqa: E402

if __name__ == "__main__":
    main(open_browser=False)
