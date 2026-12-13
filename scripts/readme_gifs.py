"""README の Example outputs の GIF を作る（元の動画、各匿名化、3種類の線画）。

サンプル動画を解析し、匿名化の方法ごとに書き出して、上に見出しの帯を付けた小さな GIF にする。
顔の入れ替えには参照顔 ea_f40_round.jpg を使う（初回は顔の画像をダウンロードする）。

    python scripts/readme_gifs.py [デバイス（既定 0。CPU なら cpu）]

必要なもの：pillow、FFmpeg。作業用のデータは一時フォルダに置き、出力は asset/ に書く。
"""
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import cv2  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

from camoface.models import ensure_faces, ffmpeg_exe, pose_weights  # noqa: E402
from camoface.pipeline import SwapSettings, TrackingSettings, analyze, export, load_analysis  # noqa: E402

SAMPLE = ROOT / "sample" / "interview.mp4"
OUT = ROOT / "asset"
FACE = "ea_f40_round.jpg"
FONT = "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"
SIZE, BAND, FPS = (400, 225), 34, 12
DARK, LIGHT = (27, 28, 35), (241, 232, 216)

# (出力名, 見出し, 人物の匿名化, 線画の種類)
OUTPUTS = [
    ("original", "Original", None, None),
    ("face_swap", "Face swap", "face_swap", None),
    ("mosaic", "Mosaic", "mosaic", None),
    ("blackout", "Blackout", "blackout", None),
    ("line_canny", "Line drawing: Canny", "none", "canny"),
    ("line_teed", "Line drawing: TEED", "none", "teed"),
    ("line_informative", "Line drawing: Informative Drawings", "none", "informative"),
]


def gif(video: Path, label: str, target: Path, work: Path) -> None:
    """動画を縮小して見出しの帯を付け、パレットを作ってから GIF にする。"""
    frames = work / f"{target.stem}_frames"
    frames.mkdir()
    font = ImageFont.truetype(FONT, 20)
    capture = cv2.VideoCapture(str(video))
    source_fps = capture.get(cv2.CAP_PROP_FPS) or FPS
    index = kept = 0
    while True:
        ok, frame = capture.read()
        if not ok:
            break
        if index * FPS / source_fps >= kept:  # 元の fps から FPS に間引く
            image = Image.fromarray(cv2.cvtColor(cv2.resize(frame, SIZE, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB))
            draw = ImageDraw.Draw(image)
            draw.rectangle((0, 0, SIZE[0], BAND), fill=DARK)
            draw.text((10, BAND // 2), label, font=font, fill=LIGHT, anchor="lm")
            image.save(frames / f"{kept:04d}.png")
            kept += 1
        index += 1
    capture.release()
    pattern = str(frames / "%04d.png")
    subprocess.run([ffmpeg_exe(), "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", pattern,
                    "-filter_complex", "split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse=dither=bayer:bayer_scale=4",
                    "-loop", "0", str(target)], check=True)


def main() -> None:
    device = sys.argv[1] if len(sys.argv) > 1 else "0"
    with tempfile.TemporaryDirectory(prefix="camo_gifs_") as temporary:
        work = Path(temporary)
        models = work / "models"
        faces = ensure_faces(work / "faces")
        analysis = analyze(SAMPLE, work / "cache", pose_weights("n", models), TrackingSettings(), device,
                           models_dir=models)
        tracks = [track["track_id"] for track in load_analysis(analysis)["tracks"]]
        for name, label, mode, style in OUTPUTS:
            if mode is None:
                video = SAMPLE
            else:
                configs = {str(track): {"mode": mode, "face_asset": str(faces / FACE), "mosaic_blocks": 14}
                           for track in tracks}
                video, _ = export(analysis, configs, work / "out" / name, models, device, SwapSettings(), "remove",
                                  fps=24, line_drawing=style is not None, line_style=style or "canny")
            gif(video, label, OUT / f"sample_{name}.gif", work)
            print(name, (OUT / f"sample_{name}.gif").stat().st_size // 1024, "KB", flush=True)


if __name__ == "__main__":
    main()
