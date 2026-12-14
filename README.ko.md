# CAMO

**C**onversation **A**nonymization and **M**asking **O**perator

<p align="center">
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/icon.png" width="220" alt="CAMO">
</p>

## 언어

- [English](https://github.com/Taiga-Mori/CAMO/blob/main/README.md)
- [日本語](https://github.com/Taiga-Mori/CAMO/blob/main/README.ja.md)
- [简体中文](https://github.com/Taiga-Mori/CAMO/blob/main/README.zh.md)
- [한국어](https://github.com/Taiga-Mori/CAMO/blob/main/README.ko.md)
- [Español](https://github.com/Taiga-Mori/CAMO/blob/main/README.es.md)

## 개요

CAMO는 대화 동영상과 정지 이미지에 나오는 인물을 익명화하는, 브라우저에서 쓰는 로컬 도구입니다. 화면에 나오는 모든 인물을 추적하고, 한 사람씩 생성된 얼굴로 교체, 모자이크, 검게 가리기, 처리 안 함 중에서 고를 수 있습니다. 프레임을 세 가지 종류 중 하나의 선화로 만들 수도 있습니다. 모든 처리는 자신의 컴퓨터에서 이루어지며 NVIDIA GPU, Apple 실리콘, CPU 어디서든 동작합니다. 화면은 영어, 일본어, 중국어 간체, 한국어, 스페인어를 지원합니다.

## 상정한 용도

**CAMO는 연구 목적으로만 쓰도록 만들었습니다. 대화 데이터 같은 녹화를 익명화하여 학회에서 발표하거나, 논문에 싣거나, 다른 연구자와 공유하기 위한 것입니다.** CAMO와 그 출력, 참조 얼굴을 범죄나 남을 해치는 일에 쓰지 마세요. 예를 들어 사람을 속이기, 다른 사람 행세하기, 사기, 괴롭힘, 실존 인물에 대한 가짜나 오해를 부르는 콘텐츠 만들기, 수사로부터 누군가의 신원 숨기기에 써서는 안 됩니다.

## 화면

![화면](https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/docs/media/camo-interface-ko.png)

샘플 동영상을 익명화한 뒤의 CAMO 브라우저 화면입니다. 왼쪽 위에 동영상 또는 이미지, 오른쪽 위에 익명화 설정과 결과, 아래쪽 전체에 인물마다 한 장씩 카드가 나오는 분석이 있습니다. 영역 사이의 경계를 끌어 크기를 바꿀 수 있고, 경계를 더블클릭하면 원래대로 돌아갑니다.

## 출력 예

<p align="center">
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_original.gif" alt="원본" width="24%" />
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_face_swap.gif" alt="얼굴 교체" width="24%" />
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_mosaic.gif" alt="모자이크" width="24%" />
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_blackout.gif" alt="검게 가리기" width="24%" />
  <br>
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_line_canny.gif" alt="선화: Canny" width="32%" />
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_line_teed.gif" alt="선화: TEED" width="32%" />
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_line_informative.gif" alt="선화: Informative Drawings" width="32%" />
</p>

위: 원본, 얼굴 교체, 모자이크, 검게 가리기. 아래: 세 가지 종류의 선화(Canny, TEED, Informative Drawings)로, 인물별 익명화는 하지 않았습니다. 입력은 [`sample/interview.mp4`](https://github.com/Taiga-Mori/CAMO/blob/main/sample/interview.mp4)로, 실존하지 않는 인물을 AI로 생성한 동영상입니다. 얼굴 교체에는 참조 얼굴 `ea_f40_round.jpg`를 썼습니다.

## 시작하기

Python 3.10 이상을 설치한 뒤 CAMO를 설치하고 실행합니다.

```bash
python -m pip install camoface
camo
```

GitHub의 최신 코드를 설치하려면 `python -m pip install "git+https://github.com/Taiga-Mori/CAMO.git"`를 쓰세요.

`camo`는 로컬 서버를 시작하고 브라우저에서 [http://127.0.0.1:8766](http://127.0.0.1:8766)을 엽니다(`--no-browser`로 열지 않기, `--port`로 포트 변경). CAMO를 다른 컴퓨터에서 실행할 때는 SSH 포트 포워딩을 쓰세요. 화면에서 로컬 파일을 읽을 수 있으므로 신뢰할 수 있는 사용자만 접근하게 하세요.

FFmpeg는 설치되어 있으면 PATH의 것을, 없으면 `imageio-ffmpeg`에 포함된 것을 씁니다. 모델과 참조 얼굴은 처음 쓸 때 내려받습니다. 모델, 업로드한 파일과 그 결과, 캐시, 직접 추가한 얼굴 이미지는 사용자별 데이터 폴더에 보관합니다(macOS: `~/Library/Application Support/CAMO`, Windows: `%LOCALAPPDATA%\CAMO`, Linux: `~/.local/share/camo`). `--data-dir`이나 `CAMO_HOME`으로 바꿀 수 있습니다. 얼굴 이미지 폴더는 `--faces DIR`(여러 번 가능)이나 `CAMO_FACES`로 추가하고, 직접 준비한 포즈 가중치는 `--model`로 지정합니다.

Google Colab(Python 3.12, NVIDIA GPU)에서는 대신 소스를 받은 폴더에서 Colab용으로 버전을 고정한 의존성을 설치하고, 세션을 다시 시작한 뒤 `python app.py`로 CAMO를 실행하세요.

```bash
pip install -r requirements-colab.txt
```

### 데스크톱 앱

macOS(Apple Silicon)와 Windows용 앱을 각 [GitHub 릴리스](https://github.com/Taiga-Mori/CAMO/releases)에 첨부하고 있습니다. macOS에서는 `CAMO-macos-arm64.zip`을 내려받아 풀고 CAMO를 여세요. Windows용은 두 가지입니다.

- `CAMO-windows-x64-cpu.zip`은 CPU로 동작하며 어떤 PC에서나 쓸 수 있습니다.
- `CAMO-windows-x64-gpu.7z`는 CUDA로 NVIDIA GPU를 씁니다. CUDA 13을 지원하는 NVIDIA 드라이버(버전 580 이상)만 있으면 됩니다. 파일 하나에 담기지 않을 때는 `.7z.001`, `.7z.002`…로 나뉘어 있습니다. 모든 조각을 같은 폴더에 내려받고 `.7z.001`을 [7-Zip](https://www.7-zip.org/)으로 풀면 하나로 합쳐집니다.

압축을 푼 `CAMO` 폴더는 통째로 쓰세요. `CAMO.exe`는 옆에 있는 `_internal` 폴더(Python과 모든 라이브러리가 들어 있음)가 있어야 실행됩니다. 폴더째라면 어디로든 옮길 수 있습니다. 바탕 화면이나 시작 메뉴에서 실행하려면 exe만 옮기지 말고 `CAMO.exe`의 바로 가기(오른쪽 클릭 → 추가 옵션 표시 → 바로 가기 만들기)를 두세요.

**처음 실행할 때의 경고.** 이 앱은 Apple이나 Microsoft의 개발자 인증서로 서명되어 있지 않으므로, 내려받은 앱을 처음 열 때 시스템이 경고합니다.

- **macOS**에서는 Apple이 CAMO를 확인할 수 없다고 나옵니다. 메시지를 닫고 **시스템 설정 → 개인정보 보호 및 보안**을 열어 CAMO에 관한 안내까지 내린 뒤 **그래도 열기**를 누르세요.
- **Windows**에서는 “Windows의 PC 보호”가 나옵니다. **추가 정보 → 실행**을 누르세요. 스마트 앱 컨트롤이 켜진 Windows 11에서는 서명되지 않은 앱이 실행할 선택지 없이 차단됩니다.

`python -m pip install "camoface[desktop]"`로 설치하면 `camo-app`이 추가되어, 브라우저 대신 전용 창에서 CAMO를 엽니다. 창을 닫으면 CAMO가 종료됩니다.

Python과 모든 의존 라이브러리를 포함한 단독 앱을 만들려면, 대상 시스템에서 소스를 받아 `python -m pip install ".[desktop]" pyinstaller`와 `pyinstaller packaging/CAMO.spec`를 실행하세요. macOS에서는 `dist/CAMO.app`, Windows에서는 `dist/CAMO/CAMO.exe`가 만들어집니다.

## 사용 방법

### 1. 동영상이나 이미지 열기

![동영상이나 이미지 열기](https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/docs/media/camo-step1-ko.png)

**파일 열기**를 누르거나 파일을 페이지에 끌어다 놓습니다. 업로드한 파일은 데이터 폴더에 보관되며 결과를 내려받을 수 있습니다. CAMO를 실행 중인 컴퓨터의 경로를 입력할 수도 있습니다. 이 경우 파일을 그 자리에서 열고, 결과는 그 옆에 `name_anonymized.mp4`로 저장합니다.

### 2. 인물 분석

![인물 분석](https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/docs/media/camo-step2-ko.png)

시간 범위(**현재 위치**는 재생 위치를 넣습니다. 끝을 비워 두면 마지막까지 분석합니다)와 분석 프레임 레이트(기본 10 fps)를 정하고 **인물 분석**을 누릅니다. YOLO26 pose 추적이 각 인물을 따라가고, 같은 프레임에서 얼굴도 검출합니다. 같은 인물의 검출 사이의 빈틈은 보간하고, 아무도 검출되지 않은 프레임은 전체를 검게 가립니다. 인물마다 카드가 하나씩 나옵니다.

### 3. 인물별 익명화 방법 고르기

![인물별 익명화 방법 고르기](https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/docs/media/camo-step3-ko.png)

카드마다 **얼굴 교체**, **모자이크**, **검게 가리기**, **처리 안 함** 중 하나를 고릅니다. **전원**으로 모든 인물을 한꺼번에 설정할 수도 있습니다. 얼굴 교체에서는 얼굴 버튼을 눌러 넣을 얼굴을 고릅니다. 얼굴 선택 화면에서는 생성된 얼굴을 뿌리, 성별, 나이, 얼굴형으로 좁힐 수 있고, **얼굴 이미지 추가**로 직접 준비한 이미지도 쓸 수 있습니다. 모자이크는 슬라이더로 거칠기를 바꿉니다. 모자이크와 검게 가리기는 얼굴 검출로 찾은 얼굴을 머리카락과 턱까지 들어가도록 넓혀 가립니다. 얼굴을 찾지 못한 프레임에서는 포즈 키포인트로 추정한 머리를 가립니다.

### 4. 익명화

![익명화](https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/docs/media/camo-step4-ko.png)

출력 프레임 레이트(기본 10 fps, 원본이 그보다 낮으면 원본의 값), 음성을 남길지, 목소리를 익명화할지(피치 변경)를 고르고, 필요하면 프레임을 선화로 만듭니다(흰 바탕에 검은 선). **종류**: **Canny**는 화면 전체의 윤곽을 그리며 빠릅니다. **TEED**(깔끔한 윤곽)와 **Informative Drawings**(스케치풍, 더 세밀함)는 학습된 모델로 시선과 표정이 남고, 인물 주변만 선화로 만들며(나머지는 흰색. **배경도 그리기**를 켜면 화면 전체), 처음 쓸 때 모델을 내려받습니다. **익명화**를 누르면 분석한 범위를 H.264 MP4로, 이미지라면 익명화한 이미지로 저장합니다. 분석한 프레임 사이의 프레임은 보간하고, 출력에는 익명화한 프레임만 씁니다. 결과는 화면에서 확인하고 내려받을 수 있습니다. 바꾸고 싶으면 설정을 바꿔 다시 익명화하세요. 분석 결과는 그대로 다시 씁니다.

얼굴 교체는 안전한 쪽을 택합니다. 교체해야 할 얼굴을 찾지 못한 프레임에서는 그 얼굴을 검게 가립니다. 얼굴 방향(좌우, 상하)의 상한을 정하면(기본은 없음) 너무 돌아간 얼굴도 검게 가립니다.

## 모델과 속도

| 처리 | 모델 | 비고 |
|---|---|---|
| 인물 추적 | YOLO26 pose(n, s, m, l, x)와 ByteTrack 또는 BoT-SORT | 기본은 Nano |
| 얼굴 검출 | SCRFD-10G(다섯 키포인트 포함) | 분석하는 각 프레임에서 화면 전체에 한 번. 얼굴은 머리 키포인트로 인물에 배정 |
| 신원 특징 | ArcFace w600k_r50 | 얼굴 이미지마다 한 번 |
| 얼굴 교체 | HyperSwap 1a/1b/1c 256(기본 1a), InSwapper 128 | |
| 선화 | Canny(OpenCV), TEED, Informative Drawings | TEED와 Informative Drawings는 PyTorch로, 인물 상자 안만 처리 |

얼굴 방향 상한에 쓰는 머리 방향은 검출기의 다섯 키포인트로 구하므로, 프레임마다 랜드마크 모델을 돌리지 않습니다. NVIDIA GPU에서는 얼굴 모델을 ONNX Runtime의 CUDA로 실행합니다(RTX A6000에서 검출 약 6 ms, 교체는 얼굴 하나당 약 8 ms, GPU 메모리는 합계 약 1.5 GB). Apple 실리콘에서는 Core ML로 실행하고 추적은 GPU(MPS)에서 실행합니다. GPU가 없으면 얼굴 교체를 할 때 프레임당 약 1초 걸립니다(1152×648, 두 사람일 때 측정). 선화 모델은 1366×768에서 한 사람일 때 RTX 3090에서 프레임당 약 10 ms(TEED)와 33 ms(Informative Drawings), 16코어 CPU에서 약 0.3초와 1.7초 걸립니다. Canny는 CPU에서 약 3 ms입니다.

## 얼굴 이미지

CAMO는 얼굴 교체용으로 가상의 참조 얼굴 864장을 제공합니다. 하나의 프롬프트 템플릿(가상, 식별 불가, 정면, 여권 사진 스타일)으로 Qwen-Image-2.1을 써서 생성했습니다. 처음 실행할 때 데이터 폴더로 내려받으며(약 37 MB, 512 px JPEG), 파일 이름은 `{ancestry}_{gender}{age}_{shape}.jpg`입니다(예: `ea_f05_oval.jpg`).

- 뿌리(ancestry): `ea` 동아시아, `sea` 동남아시아, `sa` 남아시아, `mena` 중동 또는 북아프리카, `ssa` 사하라 이남 아프리카, `eu` 유럽, `latam` 라틴아메리카(아메리카 원주민과 유럽계의 혼혈), `pi` 태평양 섬 또는 오세아니아 원주민
- 성별: `m`, `f`, 나이: `05`, `10`, `15`, `20`, `30`, `40`, `50`, `60`, `70`
- 얼굴형: `oval`, `round`, `square`, `oblong`, `heart`, `diamond`

얼굴 폴더에 있는 다른 이미지 파일도 선택지에 나옵니다.

같은 얼굴을 1024 px 원본과 함께 Hugging Face 데이터셋 [diverse-synthetic-faces](https://huggingface.co/datasets/Taiga-Mori/diverse-synthetic-faces)로 공개하고 있습니다.

## 라이선스

CAMO의 코드는 GNU Affero General Public License v3.0 이상([LICENSE](https://github.com/Taiga-Mori/CAMO/blob/main/LICENSE))으로 제공합니다. AGPL-3.0인 Ultralytics를 바탕으로 합니다. CAMO에는 모델 가중치가 들어 있지 않습니다. 각 모델은 처음 쓸 때 배포처에서 내려받으며, 그 배포처의 라이선스를 따릅니다. **InsightFace와 FaceFusion의 모델은 비상업적 연구 목적으로만 쓸 수 있고, 분석에서는 분석하는 모든 프레임에 SCRFD 얼굴 검출기를 실행하므로, CAMO 전체가 비상업적 연구용입니다.**

| 모델 | 용도 | 라이선스 |
|---|---|---|
| Ultralytics YOLO26 pose | 인물 추적 | AGPL-3.0(상업적 이용은 Ultralytics Enterprise License) |
| InsightFace SCRFD-10G | 얼굴 검출 | 비상업적 연구 목적만 |
| InsightFace ArcFace w600k_r50 | 신원 특징(얼굴 교체) | 비상업적 연구 목적만 |
| FaceFusion HyperSwap 1a/1b/1c | 얼굴 교체 | ResearchRAIL |
| InsightFace InSwapper 128 | 얼굴 교체 | 비상업적 연구 목적만 |
| TEED | 선화 | MIT |
| Informative Drawings | 선화 | MIT |
| Qwen-Image-2.1 | 참조 얼굴 생성 | Qwen Research License(비상업적 연구와 평가) |

참조 얼굴은 Qwen-Image-2.1로 생성한 것으로, 연구 목적으로만 제공합니다. 사용 방법이 이 라이선스들의 범위 안인지 확인하세요.

## 면책 조항

CAMO, 참조 얼굴, 샘플 동영상은 어떠한 보증도 없이 "있는 그대로" 제공됩니다. 개발자는 CAMO나 그 출력의 어떠한 사용에 대해서도, 그 사용으로 생긴 어떠한 결과에 대해서도 책임을 지지 않습니다. CAMO를 범죄나 남을 해치는 일에 절대 쓰지 마세요. 자동 익명화는 인물이나 얼굴을 놓칠 수 있으므로, 공유하기 전에 모든 출력을 확인하세요. 관련 법령, 규정, 라이선스, 촬영된 사람의 동의, 연구 윤리를 지키는 것은 전적으로 사용자의 책임입니다.

## 개발

소스를 받아 편집 가능 모드로 설치하고 실행합니다.

```bash
python -m pip install -e .
python app.py
```

`python app.py`는 데이터를 `.work/`에 저장하며 브라우저를 열지 않습니다. 이 README의 화면 이미지는 `scripts/readme_screenshots.py`로, 출력 예의 GIF는 `scripts/readme_gifs.py`로 만듭니다. `v0.1.0` 같은 버전 태그를 push하면 패키지를 만들어 PyPI에 공개하고, 데스크톱 앱을 GitHub 릴리스에 첨부합니다(`.github/workflows/release.yml`).

## 감사의 말

CAMO는 다음 프로젝트와 모델을 바탕으로 합니다. 개발자분들께 감사드립니다.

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
