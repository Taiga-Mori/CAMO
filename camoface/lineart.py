"""線画：Canny（エッジ検出）と、学習済みの2つのモデル（TEED、Informative Drawings）。

学習済みモデルは、既定では人物の枠（少し広げたもの）の中だけで推論し、枠の外は白にする。
background なら画面全体（背景も）を描く。
重みは初回に作者の配布元からダウンロードする（CAMO には含めない）。

モデルの定義は次のコードを書き写したもの（どちらも MIT License）。

TEED: https://github.com/xavysp/TEED (ted.py, utils/AF/Fsmish.py, utils/AF/Xsmish.py)
    Copyright (c) 2022 Xavier Soria Poma
Informative Drawings: https://github.com/carolineec/informative-drawings (model.py)
    Copyright (c) 2022 Caroline Chan

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and
associated documentation files (the "Software"), to deal in the Software without restriction,
including without limitation the rights to use, copy, modify, merge, publish, distribute,
sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or
substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT
NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES
OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN
CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
"""
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Callable

import cv2
import numpy as np

from .models import model_file

# 線画の種類。canny は画面全体、ほかは人物の枠の中だけ
LINE_STYLES = ("canny", "teed", "informative")
DEFAULT_LINE_STYLE = "canny"

# 重み：(保存名, URL, SHA256)。どちらも作者の配布元
WEIGHTS = {
    "teed": ("teed_biped_5.pth",
             "https://raw.githubusercontent.com/xavysp/TEED/main/checkpoints/BIPED/5/5_model.pth",
             "0322caf70f588355aaaf59c2bf5872b21a4b7e9f679971a7a3bb1f69b56a01ba"),
    "informative": ("informative_drawings.pth",
                    "https://huggingface.co/spaces/carolineec/informativedrawings/resolve/main/model.pth",
                    "c686ced2a666b4850b4bb6ccf0748031c3eda9f822de73a34b8979970d90f0c6"),
}

# 推論の解像度：画面の短い辺がこの長さになる縮尺で処理する（比較で見た見た目に合わせる）
DETECT_SHORT_SIDE = 768
# 人物の枠を広げる割合（髪や手先が枠からはみ出しても線が切れないように）
BOX_MARGIN = 0.08


def canny(frame: np.ndarray) -> None:
    """Canny のエッジを 2 px にして、白地に黒い線にする（その場で書き換える）。"""
    gray = cv2.GaussianBlur(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), (5, 5), 0)
    edges = cv2.dilate(cv2.Canny(gray, 40, 120), np.ones((2, 2), np.uint8))
    frame[:] = cv2.cvtColor(255 - edges, cv2.COLOR_GRAY2BGR)


def _build(style: str):
    """モデルの骨組み（torch は使うときにだけ読み込む）。"""
    import torch
    import torch.nn as nn
    import torch.nn.functional as F

    def smish(x):
        return x * torch.tanh(torch.log(1 + torch.sigmoid(x)))

    class Smish(nn.Module):
        def forward(self, x):
            return smish(x)

    if style == "teed":
        class DoubleFusion(nn.Module):
            def __init__(self, in_ch):
                super().__init__()
                self.DWconv1 = nn.Conv2d(in_ch, in_ch * 8, 3, padding=1, groups=in_ch)
                self.PSconv1 = nn.PixelShuffle(1)
                self.DWconv2 = nn.Conv2d(24, 24, 3, padding=1, groups=24)
                self.AF = Smish()

            def forward(self, x):
                attn = self.PSconv1(self.DWconv1(self.AF(x)))
                attn2 = self.PSconv1(self.DWconv2(self.AF(attn)))
                return smish((attn2 + attn).sum(1).unsqueeze(1))

        class DenseLayer(nn.Sequential):
            def __init__(self, in_features, out_features):
                super().__init__()
                self.add_module("conv1", nn.Conv2d(in_features, out_features, 3, padding=2))
                self.add_module("smish1", Smish())
                self.add_module("conv2", nn.Conv2d(out_features, out_features, 3))

            def forward(self, x):
                x1, x2 = x
                return 0.5 * (super().forward(smish(x1)) + x2), x2

        class DenseBlock(nn.Sequential):
            def __init__(self, layers, in_features, out_features):
                super().__init__()
                for index in range(layers):
                    self.add_module(f"denselayer{index + 1}", DenseLayer(in_features, out_features))
                    in_features = out_features

        class UpConvBlock(nn.Module):
            def __init__(self, in_features, up_scale):
                super().__init__()
                layers = []
                for index in range(up_scale):
                    out_features = 1 if index == up_scale - 1 else 16
                    layers += [nn.Conv2d(in_features, out_features, 1), Smish(),
                               nn.ConvTranspose2d(out_features, out_features, 2 ** up_scale, stride=2,
                                                  padding=[0, 0, 1, 3, 7][up_scale])]
                    in_features = out_features
                self.features = nn.Sequential(*layers)

            def forward(self, x):
                return self.features(x)

        class SingleConvBlock(nn.Module):
            def __init__(self, in_features, out_features, stride):
                super().__init__()
                self.conv = nn.Conv2d(in_features, out_features, 1, stride=stride)

            def forward(self, x):
                return self.conv(x)

        class DoubleConvBlock(nn.Module):
            def __init__(self, in_features, mid_features, out_features=None, stride=1, use_act=True):
                super().__init__()
                self.use_act = use_act
                self.conv1 = nn.Conv2d(in_features, mid_features, 3, padding=1, stride=stride)
                self.conv2 = nn.Conv2d(mid_features, out_features or mid_features, 3, padding=1)
                self.smish = Smish()

            def forward(self, x):
                x = self.conv2(self.smish(self.conv1(x)))
                return self.smish(x) if self.use_act else x

        class TED(nn.Module):
            def __init__(self):
                super().__init__()
                self.block_1 = DoubleConvBlock(3, 16, 16, stride=2)
                self.block_2 = DoubleConvBlock(16, 32, use_act=False)
                self.dblock_3 = DenseBlock(1, 32, 48)
                self.maxpool = nn.MaxPool2d(3, stride=2, padding=1)
                self.side_1 = SingleConvBlock(16, 32, 2)
                self.pre_dense_3 = SingleConvBlock(32, 48, 1)
                self.up_block_1 = UpConvBlock(16, 1)
                self.up_block_2 = UpConvBlock(32, 1)
                self.up_block_3 = UpConvBlock(48, 2)
                self.block_cat = DoubleFusion(3)

            def forward(self, x):
                block_1 = self.block_1(x)
                block_2 = self.block_2(block_1)
                block_2_down = self.maxpool(block_2)
                block_2_add = block_2_down + self.side_1(block_1)
                block_3, _ = self.dblock_3([block_2_add, self.pre_dense_3(block_2_down)])
                results = [self.up_block_1(block_1), self.up_block_2(block_2), self.up_block_3(block_3)]
                results.append(self.block_cat(torch.cat(results, dim=1)))
                # 4つの出力の平均に sigmoid（controlnet_aux の TEED と同じ）
                return torch.sigmoid(torch.stack(results).mean(0))

        return TED()

    class ResidualBlock(nn.Module):
        def __init__(self, features):
            super().__init__()
            self.conv_block = nn.Sequential(
                nn.ReflectionPad2d(1), nn.Conv2d(features, features, 3), nn.InstanceNorm2d(features),
                nn.ReLU(inplace=True),
                nn.ReflectionPad2d(1), nn.Conv2d(features, features, 3), nn.InstanceNorm2d(features))

        def forward(self, x):
            return x + self.conv_block(x)

    class Generator(nn.Module):
        def __init__(self, blocks=3):
            super().__init__()
            self.model0 = nn.Sequential(nn.ReflectionPad2d(3), nn.Conv2d(3, 64, 7), nn.InstanceNorm2d(64),
                                        nn.ReLU(inplace=True))
            self.model1 = nn.Sequential(nn.Conv2d(64, 128, 3, stride=2, padding=1), nn.InstanceNorm2d(128),
                                        nn.ReLU(inplace=True),
                                        nn.Conv2d(128, 256, 3, stride=2, padding=1), nn.InstanceNorm2d(256),
                                        nn.ReLU(inplace=True))
            self.model2 = nn.Sequential(*[ResidualBlock(256) for _ in range(blocks)])
            self.model3 = nn.Sequential(
                nn.ConvTranspose2d(256, 128, 3, stride=2, padding=1, output_padding=1), nn.InstanceNorm2d(128),
                nn.ReLU(inplace=True),
                nn.ConvTranspose2d(128, 64, 3, stride=2, padding=1, output_padding=1), nn.InstanceNorm2d(64),
                nn.ReLU(inplace=True))
            self.model4 = nn.Sequential(nn.ReflectionPad2d(3), nn.Conv2d(64, 1, 7), nn.Sigmoid())

        def forward(self, x):
            return self.model4(self.model3(self.model2(self.model1(self.model0(x)))))

    return Generator()


def _checked(path: Path, sha256: str) -> Path:
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != sha256:
        path.unlink(missing_ok=True)
        raise RuntimeError("The downloaded line drawing model is damaged. Try again.")
    return path


def person_regions(detections: list[dict], frame_shape) -> list[tuple[int, int, int, int]]:
    """人物の枠を少し広げ、重なるものをまとめた長方形の一覧。"""
    height, width = frame_shape[:2]
    boxes = []
    for detection in detections:
        x1, y1, x2, y2 = detection["bbox"]
        mx, my = (x2 - x1) * BOX_MARGIN, (y2 - y1) * BOX_MARGIN
        box = [max(0, int(x1 - mx)), max(0, int(y1 - my)), min(width, int(x2 + mx + 1)), min(height, int(y2 + my + 1))]
        if box[2] > box[0] and box[3] > box[1]:
            boxes.append(box)
    merged = True
    while merged:  # 重なる長方形がなくなるまでまとめる
        merged = False
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                a, b = boxes[i], boxes[j]
                if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                    boxes[i] = [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])]
                    del boxes[j]
                    merged = True
                    break
            if merged:
                break
    return [tuple(box) for box in boxes]


class LineArt:
    """線画を描く。学習済みモデルは最初に使うときに読み込む。"""

    def __init__(self, style: str, models_dir: Path, device: str = "cpu",
                 progress: Callable[[float], None] | None = None, background: bool = False):
        if style not in LINE_STYLES:
            raise ValueError(f"Unknown line drawing style: {style}")
        self.style, self.models_dir, self.device, self.progress = style, Path(models_dir), device, progress
        self.background = background  # True なら人物の周りだけでなく画面全体を描く
        self.net = None

    def _load(self):
        import torch

        name, url, sha256 = WEIGHTS[self.style]
        path = Path(self.models_dir) / name
        fresh = not path.is_file()
        path = model_file(self.models_dir, name, url, self.progress)
        if fresh:
            _checked(path, sha256)
        net = _build(self.style)
        net.load_state_dict(torch.load(path, map_location="cpu", weights_only=True))
        self.torch_device = torch.device(f"cuda:{self.device}" if self.device.isdigit() else self.device)
        self.net = net.to(self.torch_device).eval()

    def prepare(self) -> None:
        """重みのダウンロードと読み込みを先に済ませる。"""
        if self.style != "canny" and self.net is None:
            self._load()

    def _lines(self, crop: np.ndarray, scale: float) -> np.ndarray:
        """crop（BGR）の線を 0〜255 の濃さ（255 が白）で返す。"""
        import torch

        height, width = crop.shape[:2]
        multiple = 8 if self.style == "teed" else 4  # モデルの縮小の回数に合わせて辺を揃える
        h = max(multiple, int(round(height * scale / multiple)) * multiple)
        w = max(multiple, int(round(width * scale / multiple)) * multiple)
        rgb = cv2.cvtColor(cv2.resize(crop, (w, h), interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_CUBIC),
                           cv2.COLOR_BGR2RGB)
        with torch.inference_mode():
            x = torch.from_numpy(rgb).to(self.torch_device).permute(2, 0, 1)[None].float()
            if self.style == "teed":
                edge = self.net(x)[0, 0]
                # controlnet_aux と同じ段階化（safe_step, 2 段階）：薄い線を消し、残った線をはっきりさせる
                edge = (edge * 3).floor() / 2
                out = 255 - (edge * 255).clamp(0, 255)
            else:
                out = (self.net(x / 255.0)[0, 0] * 255).clamp(0, 255)
            out = out.byte().cpu().numpy()
        return cv2.resize(out, (width, height), interpolation=cv2.INTER_LINEAR)

    def apply(self, frame: np.ndarray, detections: list[dict]) -> None:
        """フレームを白地に黒い線の線画にする（その場で書き換える）。"""
        if self.style == "canny":
            canny(frame)
            return
        if self.net is None:
            self._load()
        scale = min(1.0, DETECT_SHORT_SIDE / max(1, min(frame.shape[:2])))
        height, width = frame.shape[:2]
        if self.background:
            regions = [(0, 0, width, height)]
        else:
            regions = person_regions(detections, frame.shape)
        canvas = np.full((height, width), 255, np.uint8)  # 描かない所は白
        for x1, y1, x2, y2 in regions:
            canvas[y1:y2, x1:x2] = self._lines(frame[y1:y2, x1:x2], scale)
        frame[:] = cv2.cvtColor(canvas, cv2.COLOR_GRAY2BGR)
