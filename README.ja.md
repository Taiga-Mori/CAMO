# CAMO

**C**onversation **A**nonymization and **M**asking **O**perator

<p align="center">
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/icon.png" width="220" alt="CAMO">
</p>

## 言語

- [English](https://github.com/Taiga-Mori/CAMO/blob/main/README.md)
- [日本語](https://github.com/Taiga-Mori/CAMO/blob/main/README.ja.md)
- [简体中文](https://github.com/Taiga-Mori/CAMO/blob/main/README.zh.md)
- [한국어](https://github.com/Taiga-Mori/CAMO/blob/main/README.ko.md)
- [Español](https://github.com/Taiga-Mori/CAMO/blob/main/README.es.md)

## 概要

CAMO は、会話の動画や静止画に映る人を匿名化する、ブラウザで使うローカルのツールです。映っている人を全員追跡し、一人ずつ「生成した顔への入れ替え」「モザイク」「黒塗り」「処理しない」を選べます。フレームを3種類のどれかの線画にすることもできます。処理はすべて自分のコンピューター上で行い、NVIDIA の GPU、Apple シリコン、CPU のどれでも動きます。画面は英語・日本語・簡体字中国語・韓国語・スペイン語に対応しています。

## 想定している用途

**CAMO は研究のためだけのツールです。会話データなどの記録を匿名化して、学会発表、論文、研究者どうしのデータ共有に使えるようにすることを目的としています。** CAMO、その出力、参照顔を、犯罪や他人を傷つけることに使わないでください。たとえば、人をだます、他人になりすます、詐欺、嫌がらせ、実在の人物についての偽の内容や誤解を招く内容を作る、捜査から誰かの身元を隠す、といった使い方は禁止です。

## 画面

![画面](https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/docs/media/camo-interface-ja.png)

サンプル動画を匿名化したあとのブラウザの画面です。左上が動画・画像、右上が匿名化の設定と結果、下が解析（人物ごとのカード）です。区切りの線はドラッグで動かせて、ダブルクリックで元に戻ります。

## 出力例

<p align="center">
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_original.gif" alt="元の動画" width="24%" />
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_face_swap.gif" alt="顔の入れ替え" width="24%" />
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_mosaic.gif" alt="モザイク" width="24%" />
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_blackout.gif" alt="黒塗り" width="24%" />
  <br>
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_line_canny.gif" alt="線画：Canny" width="32%" />
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_line_teed.gif" alt="線画：TEED" width="32%" />
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_line_informative.gif" alt="線画：Informative Drawings" width="32%" />
</p>

上段：元の動画、顔の入れ替え、モザイク、黒塗り。下段：3種類の線画（Canny、TEED、Informative Drawings）で、人物ごとの匿名化はかけていません。入力は [`sample/interview.mp4`](https://github.com/Taiga-Mori/CAMO/blob/main/sample/interview.mp4) で、実在しない人物を AI で生成した動画です。顔の入れ替えには参照顔 `ea_f40_round.jpg` を使っています。

## はじめかた

Python 3.10 以上を入れてから、CAMO をインストールして起動します。

```bash
python -m pip install camoface
camo
```

GitHub の最新のコードを入れる場合は `python -m pip install "git+https://github.com/Taiga-Mori/CAMO.git"` を使います。

`camo` はローカルのサーバーを起動し、ブラウザで [http://127.0.0.1:8766](http://127.0.0.1:8766) を開きます（開かない場合は `--no-browser`、ポートを変えるには `--port`）。別のマシンで動かすときは SSH のポート転送を使ってください。画面からそのマシンのファイルを読めるので、信頼できる人だけが使えるようにしてください。

FFmpeg は PATH にあればそれを使い、なければ `imageio-ffmpeg` に同梱のものを使います。モデルと参照顔は初回に使うときにダウンロードされます。モデル、アップロードしたファイルとその結果、キャッシュ、自分で追加した顔画像は、ユーザーごとのデータフォルダ（macOS：`~/Library/Application Support/CAMO`、Windows：`%LOCALAPPDATA%\CAMO`、Linux：`~/.local/share/camo`）に保存されます。場所は `--data-dir` か `CAMO_HOME` で変えられます。顔画像のフォルダは `--faces DIR`（複数指定可）か `CAMO_FACES` で追加でき、自分の姿勢推定の重みは `--model` で使えます。

Google Colab（Python 3.12、NVIDIA GPU）では、代わりにソースを取得したフォルダで Colab 用にバージョンを固定した依存関係を入れ、セッションを再起動してから `python app.py` で CAMO を起動してください。

```bash
pip install -r requirements-colab.txt
```

### デスクトップアプリ

macOS（Apple シリコン）と Windows 用のアプリを [GitHub のリリース](https://github.com/Taiga-Mori/CAMO/releases) に添付しています。macOS では `CAMO-macos-arm64.zip` をダウンロードして展開し、CAMO を開いてください。Windows 用は 2 種類あります。

- `CAMO-windows-x64-cpu.zip` は CPU で動き、どの PC でも使えます。
- `CAMO-windows-x64-gpu.7z` は CUDA で NVIDIA の GPU を使います。必要なのは CUDA 13 に対応した NVIDIA ドライバ（バージョン 580 以降）だけです。1 ファイルに収まらないときは `.7z.001`、`.7z.002`… と分割しています。すべてを同じフォルダにダウンロードし、`.7z.001` を [7-Zip](https://www.7-zip.org/) で展開すると 1 つにまとまります。

展開した `CAMO` フォルダは丸ごと使ってください。`CAMO.exe` は、Python とライブラリが入った隣の `_internal` フォルダがないと起動しません。フォルダごとなら好きな場所に移せます。デスクトップやスタートメニューから起動したいときは、exe だけを移さずに `CAMO.exe` のショートカット（右クリック → その他のオプションを確認 → ショートカットの作成）を置いてください。

**初回起動時の警告について。** アプリは Apple や Microsoft の開発者証明書で署名していないため、ダウンロードしたものを初めて開くと警告が出ます。

- **macOS** では「Apple は CAMO を検証できません」と表示されます。メッセージを閉じてから **システム設定 → プライバシーとセキュリティ** を開き、CAMO についての表示までスクロールして **このまま開く** を押してください。
- **Windows** では「Windows によって PC が保護されました」と表示されます。**詳細情報 → 実行** を押してください。スマート アプリ コントロールが有効な Windows 11 では、署名のないアプリは実行できません。

`python -m pip install "camoface[desktop]"` で `camo-app` が入ります。ブラウザではなく専用のウィンドウで CAMO を開き、ウィンドウを閉じると CAMO も終了します。

Python と依存ライブラリを含めた単体のアプリを作るには、ソースを取得したフォルダで、動かしたい OS 上で `python -m pip install ".[desktop]" pyinstaller` と `pyinstaller packaging/CAMO.spec` を実行します。macOS では `dist/CAMO.app`、Windows では `dist/CAMO/CAMO.exe` ができます。

## 使いかた

### 1. 動画や画像を開く

![動画や画像を開く](https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/docs/media/camo-step1-ja.png)

**ファイルを開く** を押すか、ページにファイルをドロップします。アップロードしたファイルはデータフォルダに保存され、結果はダウンロードできます。CAMO を動かしているマシン上のパスを入力して開くこともできます。その場合はファイルをその場所のまま開き、結果を隣に `name_anonymized.mp4` として保存します。

### 2. 人物を解析する

![人物を解析する](https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/docs/media/camo-step2-ja.png)

解析する範囲（**現在位置** で再生位置を入力。終了を空にすると最後まで）と、解析の FPS（既定は 10 fps）を選んで **人物を解析** を押します。YOLO26 の姿勢推定で一人ずつ追跡し、同じフレームで顔も検出します。同じ人の検出の抜けは補い、誰も検出されないフレームは全体を黒くします。人物ごとにカードが表示されます。

### 3. 人物ごとに匿名化の方法を選ぶ

![人物ごとに匿名化の方法を選ぶ](https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/docs/media/camo-step3-ja.png)

カードごとに **顔の入れ替え**・**モザイク**・**黒塗り**・**処理しない** を選びます。**全員** でまとめて設定することもできます。顔の入れ替えでは、顔のボタンを押して入れる顔を選びます。顔の一覧はルーツ・性別・年齢・顔の形で絞り込め、**顔画像を追加** で自分の画像も使えます。モザイクでは、スライダーで粗さを変えられます。モザイクと黒塗りは、顔検出で見つけた顔を、髪やあごまで入るように広げて隠します。顔が見つからないフレームでは、姿勢のキーポイントから推定した頭を隠します。

### 4. 匿名化する

![匿名化する](https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/docs/media/camo-step4-ja.png)

出力の FPS（既定は 10 fps、元の動画がそれより低ければその値）、音声を残すか、声を匿名化するか（ピッチを変える）を選び、必要ならフレームを線画にします（白地に黒い線）。**種類**：**Canny** は画面全体の輪郭を描き、速く処理できます。**TEED**（すっきりした輪郭）と **Informative Drawings**（スケッチ風で細かい）は学習済みのモデルで、視線や表情が残ります。人物の周りだけを線画にし（ほかは白。**背景も描く** をオンにすると画面全体）、初回にモデルをダウンロードします。**匿名化** を押すと、解析した範囲を H.264 の MP4 に、画像なら匿名化した画像に書き出します。解析したフレームの間のフレームは補間し、出力には匿名化したフレームだけを使います。結果は画面で確認してダウンロードできます。変えたいときは設定を変えて匿名化し直してください。解析結果はそのまま使い回します。

顔の入れ替えは安全側に倒しています。入れ替えるはずの顔が見つからないフレームでは、その顔を黒塗りにします。顔の向き（左右・上下）の上限を設定すると（既定はなし）、大きく横や上下を向いた顔も黒塗りにします。

## モデルと速度

| 処理 | モデル | 補足 |
|---|---|---|
| 人物の追跡 | YOLO26 pose（n, s, m, l, x）と ByteTrack または BoT-SORT | 既定は Nano |
| 顔検出 | SCRFD-10G（5点のキーポイント付き） | 解析する各フレームで画面全体に1回。顔は頭のキーポイントで人物に割り当てます |
| 本人性の特徴 | ArcFace w600k_r50 | 顔画像ごとに1回 |
| 顔の入れ替え | HyperSwap 1a/1b/1c 256（既定は 1a）、InSwapper 128 | |
| 線画 | Canny（OpenCV）、TEED、Informative Drawings | TEED と Informative Drawings は PyTorch で、人物の枠の中だけを処理 |

顔の向きの上限に使う頭の向きは、検出器の5点のキーポイントから求めるので、フレームごとにランドマークのモデルを動かすことはありません。NVIDIA の GPU では顔のモデルを ONNX Runtime の CUDA で動かします（RTX A6000 で検出が約 6 ms、入れ替えが1人あたり約 8 ms。GPU メモリは合計約 1.5 GB）。Apple シリコンでは Core ML で動かし、追跡は GPU（MPS）で動かします。GPU がない場合、顔の入れ替えありで1フレームあたり約1秒かかります（1152×648 で2人の場合）。線画のモデルは、1366×768 で1人の場合、RTX 3090 で1フレームあたり約 10 ms（TEED）と約 33 ms（Informative Drawings）、16コアの CPU で約 0.3 秒と約 1.7 秒かかります。Canny は CPU で約 3 ms です。

## 顔画像

CAMO は顔の入れ替え用に、実在しない参照顔を864枚用意しています。Qwen-Image-2.1 で、ひとつのプロンプトのひな形（実在しない・特定できない・正面・証明写真風）から生成しました。初回起動時にデータフォルダへダウンロードされ（約 37 MB、512 px の JPEG）、`{ルーツ}_{性別}{年齢}_{顔の形}.jpg`（例：`ea_f05_oval.jpg`）という名前になっています。

- ルーツ：`ea` 東アジア、`sea` 東南アジア、`sa` 南アジア、`mena` 中東・北アフリカ、`ssa` サハラ以南のアフリカ、`eu` ヨーロッパ、`latam` ラテンアメリカ（アメリカ先住民とヨーロッパの混血）、`pi` 太平洋諸島・オセアニア先住民
- 性別：`m`、`f`。年齢：`05`、`10`、`15`、`20`、`30`、`40`、`50`、`60`、`70`
- 顔の形：`oval`、`round`、`square`、`oblong`、`heart`、`diamond`

顔画像のフォルダにあるそれ以外の画像も選べます。

同じ顔は、1024px の原本とあわせて Hugging Face のデータセット [diverse-synthetic-faces](https://huggingface.co/datasets/Taiga-Mori/diverse-synthetic-faces) として公開しています。

## ライセンス

CAMO のコードは GNU Affero General Public License v3.0 以降（[LICENSE](https://github.com/Taiga-Mori/CAMO/blob/main/LICENSE)）で公開しています。AGPL-3.0 の Ultralytics を使っています。CAMO はモデルの重みを同梱していません。各モデルは初回に使うときに公開元からダウンロードされ、公開元のライセンスに従います。**InsightFace と FaceFusion のモデルは非商用の研究目的に限られ、解析では解析する全フレームで SCRFD の顔検出を動かすため、CAMO 全体が非商用の研究目的での利用になります。**

| モデル | 用途 | ライセンス |
|---|---|---|
| Ultralytics YOLO26 pose | 人物の追跡 | AGPL-3.0（商用は Ultralytics Enterprise License） |
| InsightFace SCRFD-10G | 顔検出 | 非商用の研究目的のみ |
| InsightFace ArcFace w600k_r50 | 本人性の特徴（顔の入れ替え） | 非商用の研究目的のみ |
| FaceFusion HyperSwap 1a/1b/1c | 顔の入れ替え | ResearchRAIL |
| InsightFace InSwapper 128 | 顔の入れ替え | 非商用の研究目的のみ |
| TEED | 線画 | MIT |
| Informative Drawings | 線画 | MIT |
| Qwen-Image-2.1 | 参照顔の生成 | Qwen Research License（非商用の研究・評価） |

参照顔は Qwen-Image-2.1 で生成したもので、研究目的に限って提供しています。利用方法がこれらのライセンスの範囲内か確認してください。

## 免責事項

CAMO、参照顔、サンプル動画は「現状のまま」提供するもので、いかなる保証もしません。CAMO やその出力の利用、およびその利用によって生じたいかなる結果についても、作者は一切の責任を負いません。犯罪や他人を傷つけることには決して使わないでください。自動の匿名化では人物や顔を見落とすことがあるので、共有する前に必ずすべての出力を確認してください。法令、規則、ライセンス、撮影された人の同意、研究倫理に沿った利用であるかを確認する責任は、すべて利用者にあります。

## 開発

ソースを取得したフォルダを編集可能モードでインストールし、そこから起動します。

```bash
python -m pip install -e .
python app.py
```

`python app.py` はデータを `.work/` に保存し、ブラウザは開きません。この README の画面の画像は `scripts/readme_screenshots.py` で、出力例の GIF は `scripts/readme_gifs.py` で作っています。`v0.1.0` のようなバージョンのタグを push すると、パッケージを作って PyPI に公開し、デスクトップアプリを GitHub のリリースに添付します（`.github/workflows/release.yml`）。

## 謝辞

CAMO は次のプロジェクトとモデルを使っています。開発者の皆さまに感謝します。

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
