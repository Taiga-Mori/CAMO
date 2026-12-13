"""Run CAMO from a source checkout: `python app.py`.

Keeps models, uploads, outputs and caches in this checkout's .work/ folder and does not open a
browser. Installed copies use the `camo` command instead.
"""
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
os.environ.setdefault("CAMO_HOME", str(HERE / ".work"))

from camoface.app import main  # noqa: E402

if __name__ == "__main__":
    main(open_browser=False)
