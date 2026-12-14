# CAMO

**C**onversation **A**nonymization and **M**asking **O**perator

<p align="center">
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/icon.png" width="220" alt="CAMO">
</p>

## Languages

- [English](https://github.com/Taiga-Mori/CAMO/blob/main/README.md)
- [日本語](https://github.com/Taiga-Mori/CAMO/blob/main/README.ja.md)
- [简体中文](https://github.com/Taiga-Mori/CAMO/blob/main/README.zh.md)
- [한국어](https://github.com/Taiga-Mori/CAMO/blob/main/README.ko.md)
- [Español](https://github.com/Taiga-Mori/CAMO/blob/main/README.es.md)

## Overview

CAMO is a local browser workbench for anonymizing the people in conversation videos and still images. It tracks every person, and for each one you choose to swap their face with a generated one, pixelate it, black it out, or leave it. The frames can also be turned into a line drawing, with one of three styles. Everything runs on your own computer, on an NVIDIA GPU, Apple silicon or the CPU. The interface is available in English, Japanese, Simplified Chinese, Korean and Spanish.

## Intended use

**CAMO is meant only for research: anonymizing recordings such as conversation data so that they can be presented at conferences, published in papers or shared with other researchers.** Do not use CAMO, its outputs or its reference faces for crime or to harm anyone, for example to deceive people, impersonate someone, commit fraud, harass, make fake or misleading content about real people, or hide anyone's identity from an investigation.

## Interface

![Interface](https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/docs/media/camo-interface-en.png)

CAMO in the browser after anonymizing the sample video: the video or image top left, the anonymization settings and the result top right, and the analysis with one card per person across the bottom. Drag the borders between the areas to resize them; double-click a border to reset it.

## Example outputs

<p align="center">
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_original.gif" alt="Original" width="24%" />
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_face_swap.gif" alt="Face swap" width="24%" />
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_mosaic.gif" alt="Mosaic" width="24%" />
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_blackout.gif" alt="Blackout" width="24%" />
  <br>
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_line_canny.gif" alt="Line drawing: Canny" width="32%" />
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_line_teed.gif" alt="Line drawing: TEED" width="32%" />
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_line_informative.gif" alt="Line drawing: Informative Drawings" width="32%" />
</p>

Top: original, face swap, mosaic, blackout. Bottom: the three styles of line drawing (Canny, TEED, Informative Drawings), without any per-person anonymization. The input is [`sample/interview.mp4`](https://github.com/Taiga-Mori/CAMO/blob/main/sample/interview.mp4), an AI-generated video of a person who does not exist. The face swap uses the reference face `ea_f40_round.jpg`.

## Quick start

Install Python 3.10 or newer, then install CAMO and start it:

```bash
python -m pip install camoface
camo
```

To install the latest code from GitHub instead, use `python -m pip install "git+https://github.com/Taiga-Mori/CAMO.git"`.

`camo` starts the local server and opens [http://127.0.0.1:8766](http://127.0.0.1:8766) in your browser (`--no-browser` to skip, `--port` to change the port). Use SSH port forwarding if CAMO runs on another machine. The interface can read local files, so keep it accessible only to trusted users.

FFmpeg is used from your PATH when installed, otherwise the copy bundled with `imageio-ffmpeg`. Models and the reference faces download on first use. Models, uploaded files, their results, caches and your own face images are kept in a per-user data folder (macOS: `~/Library/Application Support/CAMO`, Windows: `%LOCALAPPDATA%\CAMO`, Linux: `~/.local/share/camo`); change it with `--data-dir` or `CAMO_HOME`. Add more face image folders with `--faces DIR` (repeatable) or `CAMO_FACES`, and your own pose weights with `--model`.

On Google Colab (Python 3.12, NVIDIA GPU), install the Colab-specific pinned requirements from a source checkout instead, restart the session, then start CAMO with `python app.py`:

```bash
pip install -r requirements-colab.txt
```

### Desktop app

Ready-made apps for macOS (Apple Silicon) and Windows are attached to each [GitHub release](https://github.com/Taiga-Mori/CAMO/releases). On macOS, download `CAMO-macos-arm64.zip`, unpack it and open CAMO. Windows has two builds:

- `CAMO-windows-x64-cpu.zip` runs on any PC, on the CPU.
- `CAMO-windows-x64-gpu.7z` uses an NVIDIA GPU through CUDA. It needs only an NVIDIA driver recent enough for CUDA 13 (version 580 or later). When it is too large for one file it comes in parts (`.7z.001`, `.7z.002`, …): download every part into one folder and extract `.7z.001` with [7-Zip](https://www.7-zip.org/), which joins them.

Keep the unpacked `CAMO` folder whole: `CAMO.exe` needs the `_internal` folder next to it, which holds Python and every library. Move the whole folder wherever you like, and to start CAMO from the desktop or the Start menu, make a shortcut to `CAMO.exe` (right-click → Show more options → Create shortcut) instead of moving the exe on its own.

**Warning on first launch.** The apps are not signed with an Apple or Microsoft developer certificate, so your system warns you the first time you open a downloaded copy:

- **macOS** says that Apple cannot verify CAMO. Close the message, then open **System Settings → Privacy & Security**, scroll to the note about CAMO and click **Open Anyway**.
- **Windows** shows “Windows protected your PC”. Click **More info → Run anyway**. Windows 11 with Smart App Control on blocks unsigned apps without offering to run them.

`python -m pip install "camoface[desktop]"` adds `camo-app`, which opens CAMO in its own window instead of the browser; closing the window stops CAMO.

To build a standalone app that includes Python and all dependencies, run `python -m pip install ".[desktop]" pyinstaller` and `pyinstaller packaging/CAMO.spec` from a source checkout on the target system: macOS produces `dist/CAMO.app`, Windows `dist/CAMO/CAMO.exe`.

## Workflow

### 1. Open a video or image

![Open a video or image](https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/docs/media/camo-step1-en.png)

**Open file** or drop a file on the page; an uploaded file is kept in the data folder, and the result can be downloaded. You can also type a path on the machine running CAMO: the file is opened where it is, and the result is saved next to it as `name_anonymized.mp4`.

### 2. Analyze the people

![Analyze the people](https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/docs/media/camo-step2-en.png)

Choose the time range (**Here** fills in the playback position; leave the end empty to analyze to the end) and the analysis frame rate (10 fps by default), then press **Analyze people**. YOLO26 pose tracking follows each person, and faces are detected in the same frames. Gaps between detections of the same person are filled in, and frames in which nobody is detected are blacked out completely. Each person gets a card.

### 3. Choose how to anonymize each person

![Choose how to anonymize each person](https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/docs/media/camo-step3-en.png)

On each card, choose **Face swap**, **Mosaic**, **Blackout** or **Do not process**; **Everyone** sets all people at once. For face swap, click the face button to pick the face to put in: the face picker filters the generated faces by ancestry, gender, age and face shape, and **Add face image** adds your own. For mosaic, a slider sets how coarse it is. Mosaic and blackout cover the face found by the face detector, widened to take in the hair and chin; where no face is found, they cover the head estimated from the pose keypoints.

### 4. Anonymize

![Anonymize](https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/docs/media/camo-step4-en.png)

Choose the output frame rate (10 fps by default, or the source rate if lower), whether to keep the audio and whether to anonymize the voice (pitch shift), and optionally turn the frames into a line drawing (black lines on white). **Style**: **Canny** draws the edges of the whole frame and is fast; **TEED** (clean outlines) and **Informative Drawings** (sketch-like, more detail) are learned models that keep gaze and expression, draw only around the people (the rest is white, unless **Background too** is on) and download their model on first use. Press **Anonymize**: CAMO writes an H.264 MP4 of the analyzed range, or the anonymized image. Frames between analyzed frames are interpolated, and only anonymized frames go into the output. Preview the result and download it; to change it, adjust the settings and anonymize again, and the analysis is reused.

Face swap is cautious: a face that should be swapped is blacked out in any frame where it is not found. Optional yaw and pitch limits (none by default) also black out faces turned too far away.

## Models and speed

| Stage | Model | Notes |
|---|---|---|
| Person tracking | YOLO26 pose (n, s, m, l, x) with ByteTrack or BoT-SORT | Nano is the default |
| Face detection | SCRFD-10G with five keypoints | once per analyzed frame on the whole frame; faces are matched to people by their head keypoints |
| Identity | ArcFace w600k_r50 | once per face image |
| Face swap | HyperSwap 1a/1b/1c 256 (default 1a), InSwapper 128 | |
| Line drawing | Canny (OpenCV), TEED, Informative Drawings | TEED and Informative Drawings run with PyTorch, only inside the people's boxes |

Head pose for the optional angle limits comes from the detector's five keypoints, so no landmark model runs per frame. On NVIDIA GPUs the face models run through ONNX Runtime's CUDA provider (about 6 ms for detection and 8 ms per swapped face on an RTX A6000; about 1.5 GB of GPU memory in total). On Apple silicon they run through Core ML and tracking runs on the GPU (MPS). Without a GPU, expect about a second per frame with face swap (measured with two people at 1152×648). The line drawing models take about 10 ms (TEED) and 33 ms (Informative Drawings) per frame on an RTX 3090 for one person at 1366×768, and about 0.3 s and 1.7 s on a 16-core CPU; Canny takes about 3 ms on the CPU.

## Face images

CAMO offers 864 fictional reference faces for face swap, generated with Qwen-Image-2.1 from one prompt template (fictional, non-identifiable, frontal, passport-style). They are downloaded on first launch (about 37 MB, 512 px JPEG) into the data folder, named `{ancestry}_{gender}{age}_{shape}.jpg` (for example `ea_f05_oval.jpg`):

- ancestry: `ea` East Asian, `sea` Southeast Asian, `sa` South Asian, `mena` Middle Eastern or North African, `ssa` Sub-Saharan African, `eu` European, `latam` Latin American (mixed Indigenous American and European ancestry), `pi` Pacific Islander or Indigenous Oceanian
- gender: `m`, `f`; age: `05`, `10`, `15`, `20`, `30`, `40`, `50`, `60`, `70`
- face shape: `oval`, `round`, `square`, `oblong`, `heart`, `diamond`

Any other image file in a face folder is offered too.

The same faces, with the 1024 px originals, are published as the Hugging Face dataset [diverse-synthetic-faces](https://huggingface.co/datasets/Taiga-Mori/diverse-synthetic-faces).

## Licenses

CAMO's code is licensed under the GNU Affero General Public License v3.0 or later ([LICENSE](https://github.com/Taiga-Mori/CAMO/blob/main/LICENSE)); it builds on Ultralytics, which is AGPL-3.0. CAMO does not ship model weights: each model is downloaded from its publisher on first use, under that publisher's license. **The InsightFace and FaceFusion models are for non-commercial research only, and the analysis runs the SCRFD face detector on every analyzed frame, so CAMO as a whole is for non-commercial research.**

| Model | Used for | License |
|---|---|---|
| Ultralytics YOLO26 pose | person tracking | AGPL-3.0 (Ultralytics Enterprise License for commercial use) |
| InsightFace SCRFD-10G | face detection | non-commercial research only |
| InsightFace ArcFace w600k_r50 | face identity (face swap) | non-commercial research only |
| FaceFusion HyperSwap 1a/1b/1c | face swap | ResearchRAIL |
| InsightFace InSwapper 128 | face swap | non-commercial research only |
| TEED | line drawing | MIT |
| Informative Drawings | line drawing | MIT |
| Qwen-Image-2.1 | generating the reference faces | Qwen Research License (non-commercial research and evaluation) |

The reference faces were generated with Qwen-Image-2.1 and are provided for research use only. Check that your use is covered by these licenses.

## Disclaimer

CAMO, the reference faces and the sample video are provided "as is", without warranty of any kind. The authors accept no responsibility or liability for any use of CAMO or its outputs, or for any consequence of that use. Never use CAMO for crime or to harm anyone. Automatic anonymization can miss people or faces, so check every output before you share it. You are solely responsible for making sure that your use complies with applicable laws, regulations, licenses, consent from the people recorded and research ethics.

## Development

Install the checkout in editable mode and run CAMO from it:

```bash
python -m pip install -e .
python app.py
```

`python app.py` keeps its data in `.work/` and does not open a browser. The screenshots in this README are made with `scripts/readme_screenshots.py`, and the example GIFs with `scripts/readme_gifs.py`. Pushing a version tag such as `v0.1.0` builds the packages, publishes them to PyPI and attaches the desktop apps to a GitHub release (`.github/workflows/release.yml`).

## Acknowledgements

CAMO is built on the following projects and models. We thank their authors.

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
