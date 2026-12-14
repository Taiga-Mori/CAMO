# CAMO

**C**onversation **A**nonymization and **M**asking **O**perator

<p align="center">
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/icon.png" width="220" alt="CAMO">
</p>

## 语言

- [English](https://github.com/Taiga-Mori/CAMO/blob/main/README.md)
- [日本語](https://github.com/Taiga-Mori/CAMO/blob/main/README.ja.md)
- [简体中文](https://github.com/Taiga-Mori/CAMO/blob/main/README.zh.md)
- [한국어](https://github.com/Taiga-Mori/CAMO/blob/main/README.ko.md)
- [Español](https://github.com/Taiga-Mori/CAMO/blob/main/README.es.md)

## 概述

CAMO 是一个在浏览器中使用的本地工具，用于对对话视频和静态图像中的人物进行匿名化。它会跟踪画面中的每个人，并可为每个人分别选择：换成生成的人脸、马赛克、涂黑或不处理。也可以把画面转换为三种线稿之一。所有处理都在你自己的电脑上完成，支持 NVIDIA GPU、Apple 芯片和 CPU。界面支持英语、日语、简体中文、韩语和西班牙语。

## 预期用途

**CAMO 仅用于研究：对对话数据等录像进行匿名化，以便在学术会议上展示、在论文中发表或与其他研究者共享。** 请勿将 CAMO、其输出或参考人脸用于犯罪或伤害他人，例如欺骗他人、冒充他人、诈骗、骚扰、制作关于真实人物的虚假或误导性内容，或在调查中隐藏他人的身份。

## 界面

![界面](https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/docs/media/camo-interface-zh.png)

这是对示例视频完成匿名化后的浏览器界面：左上是视频或图像，右上是匿名化设置和结果，下方是分析（每个人一张卡片）。可以拖动区域之间的分隔线调整大小，双击分隔线恢复默认。

## 输出示例

<p align="center">
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_original.gif" alt="原视频" width="24%" />
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_face_swap.gif" alt="换脸" width="24%" />
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_mosaic.gif" alt="马赛克" width="24%" />
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_blackout.gif" alt="涂黑" width="24%" />
  <br>
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_line_canny.gif" alt="线稿：Canny" width="32%" />
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_line_teed.gif" alt="线稿：TEED" width="32%" />
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_line_informative.gif" alt="线稿：Informative Drawings" width="32%" />
</p>

上排：原视频、换脸、马赛克、涂黑。下排：三种线稿（Canny、TEED、Informative Drawings），未进行逐人匿名化。输入为 [`sample/interview.mp4`](https://github.com/Taiga-Mori/CAMO/blob/main/sample/interview.mp4)，这是用 AI 生成的、人物并不存在的视频。换脸使用的参考人脸是 `ea_f40_round.jpg`。

## 快速开始

安装 Python 3.10 或更高版本，然后安装并启动 CAMO：

```bash
python -m pip install camoface
camo
```

如需安装 GitHub 上的最新代码，请使用 `python -m pip install "git+https://github.com/Taiga-Mori/CAMO.git"`。

`camo` 会启动本地服务器，并在浏览器中打开 [http://127.0.0.1:8766](http://127.0.0.1:8766)（使用 `--no-browser` 不打开浏览器，使用 `--port` 更改端口）。在其他机器上运行时，请使用 SSH 端口转发。界面可以读取本机文件，请只让可信的用户访问。

如果 PATH 中有 FFmpeg 则使用它，否则使用 `imageio-ffmpeg` 自带的版本。模型和参考人脸会在首次使用时下载。模型、上传的文件及其结果、缓存以及你自己添加的人脸图像保存在每个用户的数据文件夹中（macOS：`~/Library/Application Support/CAMO`，Windows：`%LOCALAPPDATA%\CAMO`，Linux：`~/.local/share/camo`），可用 `--data-dir` 或 `CAMO_HOME` 更改。可用 `--faces DIR`（可重复）或 `CAMO_FACES` 添加人脸图像文件夹，用 `--model` 使用自己的姿态估计权重。

在 Google Colab（Python 3.12，NVIDIA GPU）上，请改为在源码目录中安装为 Colab 固定版本的依赖，重启会话后用 `python app.py` 启动 CAMO：

```bash
pip install -r requirements-colab.txt
```

### 桌面应用

适用于 macOS（Apple 芯片）和 Windows 的应用附在每个 [GitHub release](https://github.com/Taiga-Mori/CAMO/releases) 中。macOS 请下载 `CAMO-macos-arm64.zip`，解压后打开 CAMO。Windows 有两个版本：

- `CAMO-windows-x64-cpu.zip` 使用 CPU 运行，任何电脑都能用。
- `CAMO-windows-x64-gpu.7z` 通过 CUDA 使用 NVIDIA GPU，只需要支持 CUDA 13 的 NVIDIA 驱动（580 或更高版本）。文件太大时会分卷（`.7z.001`、`.7z.002`……）：把所有分卷下载到同一文件夹，用 [7-Zip](https://www.7-zip.org/) 解压 `.7z.001` 即可合并。

请完整保留解压出的 `CAMO` 文件夹：`CAMO.exe` 需要旁边的 `_internal` 文件夹（里面是 Python 和所有库）。可以把整个文件夹移到任意位置；想从桌面或开始菜单启动时，请创建 `CAMO.exe` 的快捷方式（右键 → 显示更多选项 → 创建快捷方式），不要只移动 exe。

**首次启动时的警告。** 应用没有使用 Apple 或 Microsoft 的开发者证书签名，因此首次打开下载的副本时系统会发出警告：

- **macOS** 会提示 Apple 无法验证 CAMO。关闭提示后，打开 **系统设置 → 隐私与安全性**，滚动到关于 CAMO 的提示，点击 **仍要打开**。
- **Windows** 会显示“Windows 已保护你的电脑”。点击 **更多信息 → 仍要运行**。开启了智能应用控制的 Windows 11 会直接阻止未签名的应用。

`python -m pip install "camoface[desktop]"` 会添加 `camo-app`，它在独立窗口而不是浏览器中打开 CAMO；关闭窗口即退出 CAMO。

要构建包含 Python 和所有依赖的独立应用，请在目标系统上于源码目录中运行 `python -m pip install ".[desktop]" pyinstaller` 和 `pyinstaller packaging/CAMO.spec`：macOS 生成 `dist/CAMO.app`，Windows 生成 `dist/CAMO/CAMO.exe`。

## 使用流程

### 1. 打开视频或图像

![打开视频或图像](https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/docs/media/camo-step1-zh.png)

点击 **打开文件** 或把文件拖放到页面上；上传的文件保存在数据文件夹中，结果可以下载。也可以输入运行 CAMO 的机器上的路径：文件会在原位置打开，结果保存在旁边，名为 `name_anonymized.mp4`。

### 2. 分析人物

![分析人物](https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/docs/media/camo-step2-zh.png)

选择时间范围（**当前位置** 填入播放位置；结束留空则分析到结尾）和分析帧率（默认 10 fps），然后点击 **分析人物**。YOLO26 姿态跟踪逐一跟踪每个人，并在同一帧中检测人脸。同一人物检测之间的空缺会被补全，没有检测到任何人的帧会整帧涂黑。每个人会显示一张卡片。

### 3. 为每个人选择匿名化方式

![为每个人选择匿名化方式](https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/docs/media/camo-step3-zh.png)

在每张卡片上选择 **换脸**、**马赛克**、**涂黑** 或 **不处理**；**所有人** 可一次设置所有人。换脸时点击人脸按钮选择要换入的人脸：人脸选择器可按祖源、性别、年龄和脸型筛选生成的人脸，**添加人脸图像** 可加入你自己的图像。马赛克可用滑块调整粗细。马赛克和涂黑会遮住人脸检测找到的脸，并向外扩展以包含头发和下巴；找不到人脸的帧则遮住根据姿态关键点估计的头部。

### 4. 匿名化

![匿名化](https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/docs/media/camo-step4-zh.png)

选择输出帧率（默认 10 fps，若原视频更低则使用原帧率）、是否保留音频以及是否匿名化声音（变调），还可以把画面转换为线稿（白底黑线）。**类型**：**Canny** 描绘整个画面的边缘，速度快；**TEED**（干净的轮廓）和 **Informative Drawings**（素描风格，更细致）是训练好的模型，能保留视线和表情，只在人物周围绘制（其余为白色；打开 **也绘制背景** 则绘制整个画面），首次使用时下载模型。点击 **匿名化** 后，CAMO 将分析的范围输出为 H.264 MP4，图像则输出匿名化后的图像。分析帧之间的帧会被插值，输出只使用匿名化后的帧。可以在界面中预览并下载结果；如需修改，调整设置后重新匿名化即可，分析结果会被复用。

换脸偏向保守：在找不到应换脸的人脸的帧中，会把该人脸涂黑。设置了可选的偏航角和俯仰角上限时（默认无），转向过大的人脸也会被涂黑。

## 模型与速度

| 阶段 | 模型 | 说明 |
|---|---|---|
| 人物跟踪 | YOLO26 pose（n, s, m, l, x）配合 ByteTrack 或 BoT-SORT | 默认 Nano |
| 人脸检测 | SCRFD-10G（带五个关键点） | 每个分析帧对整个画面运行一次；根据头部关键点把人脸分配给人物 |
| 身份特征 | ArcFace w600k_r50 | 每张人脸图像一次 |
| 换脸 | HyperSwap 1a/1b/1c 256（默认 1a）、InSwapper 128 | |
| 线稿 | Canny（OpenCV）、TEED、Informative Drawings | TEED 和 Informative Drawings 用 PyTorch 运行，只处理人物框内 |

可选角度上限所用的头部姿态由检测器的五个关键点计算，因此不需要逐帧运行关键点模型。在 NVIDIA GPU 上，人脸模型通过 ONNX Runtime 的 CUDA 运行（RTX A6000 上检测约 6 ms，每张换脸约 8 ms；GPU 显存合计约 1.5 GB）。在 Apple 芯片上通过 Core ML 运行，跟踪在 GPU（MPS）上运行。没有 GPU 时，换脸约每帧 1 秒（1152×648、两人时测得）。线稿模型在 1366×768、一人时，RTX 3090 上每帧约 10 ms（TEED）和 33 ms（Informative Drawings），16 核 CPU 上约 0.3 秒和 1.7 秒；Canny 在 CPU 上约 3 ms。

## 人脸图像

CAMO 提供 864 张用于换脸的虚构参考人脸，由 Qwen-Image-2.1 根据同一个提示词模板（虚构、不可识别、正面、证件照风格）生成。它们会在首次启动时下载到数据文件夹（约 37 MB，512 px JPEG），命名为 `{祖源}_{性别}{年龄}_{脸型}.jpg`（例如 `ea_f05_oval.jpg`）：

- 祖源：`ea` 东亚，`sea` 东南亚，`sa` 南亚，`mena` 中东或北非，`ssa` 撒哈拉以南非洲，`eu` 欧洲，`latam` 拉丁美洲（美洲原住民与欧洲混血），`pi` 太平洋岛民或大洋洲原住民
- 性别：`m`、`f`；年龄：`05`、`10`、`15`、`20`、`30`、`40`、`50`、`60`、`70`
- 脸型：`oval`、`round`、`square`、`oblong`、`heart`、`diamond`

人脸文件夹中的其他图像也可以选择。

这些人脸连同 1024 px 的原图一起，以 Hugging Face 数据集 [diverse-synthetic-faces](https://huggingface.co/datasets/Taiga-Mori/diverse-synthetic-faces) 的形式公开。

## 许可证

CAMO 的代码采用 GNU Affero General Public License v3.0 或更高版本（[LICENSE](https://github.com/Taiga-Mori/CAMO/blob/main/LICENSE)），并基于 AGPL-3.0 的 Ultralytics。CAMO 不附带模型权重：每个模型在首次使用时从其发布者处下载，并遵循发布者的许可证。**InsightFace 和 FaceFusion 的模型仅限非商业研究使用，而分析会在每个分析帧上运行 SCRFD 人脸检测，因此 CAMO 整体仅供非商业研究使用。**

| 模型 | 用途 | 许可证 |
|---|---|---|
| Ultralytics YOLO26 pose | 人物跟踪 | AGPL-3.0（商业使用需 Ultralytics Enterprise License） |
| InsightFace SCRFD-10G | 人脸检测 | 仅限非商业研究 |
| InsightFace ArcFace w600k_r50 | 身份特征（换脸） | 仅限非商业研究 |
| FaceFusion HyperSwap 1a/1b/1c | 换脸 | ResearchRAIL |
| InsightFace InSwapper 128 | 换脸 | 仅限非商业研究 |
| TEED | 线稿 | MIT |
| Informative Drawings | 线稿 | MIT |
| Qwen-Image-2.1 | 生成参考人脸 | Qwen Research License（非商业研究与评估） |

参考人脸由 Qwen-Image-2.1 生成，仅供研究使用。请确认你的使用方式符合这些许可证。

## 免责声明

CAMO、参考人脸和示例视频均按“原样”提供，不作任何形式的保证。对于 CAMO 及其输出的任何使用，以及由此产生的任何后果，作者概不负责。绝不要将 CAMO 用于犯罪或伤害他人。自动匿名化可能会漏掉人物或人脸，请在分享前检查所有输出。确保使用方式符合适用的法律法规、许可证、被拍摄者的同意以及研究伦理，完全是使用者自己的责任。

## 开发

以可编辑模式安装源码目录并从中运行 CAMO：

```bash
python -m pip install -e .
python app.py
```

`python app.py` 将数据保存在 `.work/` 中，并且不会打开浏览器。本 README 中的界面截图由 `scripts/readme_screenshots.py` 生成，输出示例的 GIF 由 `scripts/readme_gifs.py` 生成。推送 `v0.1.0` 这样的版本标签后，会构建软件包、发布到 PyPI，并把桌面应用附加到 GitHub release（`.github/workflows/release.yml`）。

## 致谢

CAMO 基于以下项目和模型构建，感谢它们的作者。

- Ultralytics YOLO
  - https://docs.ultralytics.com/
- ByteTrack
  - https://github.com/FoundationVision/ByteTrack
- BoT-SORT
  - https://github.com/NirAharon/BoT-SORT
- InsightFace (SCRFD, ArcFace, InSwapper)
  - https://github.com/deepinsight/insightface
- FaceFusion (HyperSwap)
  - https://github.com/facefusion/facefusion
- Qwen-Image
  - https://github.com/QwenLM/Qwen-Image
- ONNX Runtime
  - https://onnxruntime.ai/
- OpenCV
  - https://github.com/opencv/opencv
- FFmpeg
  - https://ffmpeg.org/
- TEED
  - https://github.com/xavysp/TEED
- Informative Drawings
  - https://github.com/carolineec/informative-drawings
- pywebview
  - https://pywebview.flowrl.com/
