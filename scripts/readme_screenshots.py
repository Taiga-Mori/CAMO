"""README 用の画面の画像（全体1枚と手順ごと4枚）を、言語ごとに作る。

CAMO のサーバーを起動しておき、そのアドレスを渡して実行する。サンプル動画をアップロードして
実際に解析・匿名化しながら撮影し、操作する場所を番号付きの黄色い枠で示して、説明は画像の下に並べる。

    python -m camoface --no-browser --port 8905 --data-dir /tmp/camo-readme
    python scripts/readme_screenshots.py http://127.0.0.1:8905

必要なもの：pip install playwright pillow と playwright install chromium、Noto Sans CJK のフォント。
"""
import io
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "media"
SAMPLE = ROOT / "sample" / "interview.mp4"
FACE = "ea_f40_round.jpg"
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_INDEX = {"en": 0, "ja": 0, "es": 0, "zh": 2, "ko": 1}  # ttc の中の字形（0 は日本語、1 は韓国語、2 は簡体字）
AMBER, DARK, LIGHT = (249, 185, 49), (27, 28, 35), (241, 232, 216)
BAND = 56  # 画像の上に足す見出しの帯の高さ

# 見出しと吹き出しの文言。README の読み手に合わせて各言語で書く。
TEXT = {
    "en": {
        "titles": ["Open a video or image", "Analyze the people", "Choose how to anonymize each person", "Anonymize"],
        "open": "Open a file (or drop it on the page)", "path": "Or type a path on the machine running CAMO",
        "range": "Time range to analyze (Here = playback position)", "fps": "Analysis rate; faces are detected at this rate too",
        "analyze": "Find and track everyone", "cards": "One card per tracked person",
        "mode": "Face swap, mosaic, blackout or no processing", "face": "Pick the face to put in",
        "all": "Set everyone at once",
        "efps": "Output rate; frames in between are interpolated", "audio": "Keep the audio, anonymize the voice",
        "line": "Turn the frames into a line drawing", "detail": "Kind of line drawing (Canny, TEED, Informative Drawings)", "export": "Write the anonymized video",
        "result": "Preview and download the result",
    },
    "ja": {
        "titles": ["動画や画像を開く", "人物を解析する", "人物ごとに匿名化の方法を選ぶ", "匿名化する"],
        "open": "ファイルを開く（ページにドロップしても可）", "path": "CAMO を動かすマシン上のパスでも開ける",
        "range": "解析する範囲（「現在位置」で再生位置を入力）", "fps": "解析の FPS。顔もこの間隔で検出",
        "analyze": "映っている人を全員見つけて追跡", "cards": "追跡した人物ごとのカード",
        "mode": "顔の入れ替え・モザイク・黒塗り・処理しない", "face": "入れる顔を選ぶ",
        "all": "全員をまとめて設定",
        "efps": "出力の FPS。間のフレームは補間", "audio": "音声を残す・声を匿名化する",
        "line": "フレームを線画にする", "detail": "線画の種類（Canny・TEED・Informative Drawings）", "export": "匿名化した動画を書き出す",
        "result": "結果を確認してダウンロード",
    },
    "zh": {
        "titles": ["打开视频或图像", "分析人物", "为每个人选择匿名化方式", "匿名化"],
        "open": "打开文件（也可以拖放到页面上）", "path": "也可以输入运行 CAMO 的机器上的路径",
        "range": "要分析的时间范围（“当前位置”填入播放位置）", "fps": "分析帧率；人脸也按此帧率检测",
        "analyze": "找到并跟踪所有人", "cards": "每个被跟踪的人一张卡片",
        "mode": "换脸、马赛克、涂黑或不处理", "face": "选择要换入的人脸",
        "all": "一次设置所有人",
        "efps": "输出帧率；中间的帧会被插值", "audio": "保留音频、匿名化声音",
        "line": "把画面转为线稿", "detail": "线稿的类型（Canny、TEED、Informative Drawings）", "export": "输出匿名化后的视频",
        "result": "预览并下载结果",
    },
    "ko": {
        "titles": ["동영상이나 이미지 열기", "인물 분석", "인물별 익명화 방법 고르기", "익명화"],
        "open": "파일 열기(페이지에 끌어다 놓아도 됨)", "path": "CAMO를 실행 중인 컴퓨터의 경로로도 열 수 있음",
        "range": "분석할 범위(‘현재 위치’로 재생 위치 입력)", "fps": "분석 FPS. 얼굴도 이 간격으로 검출",
        "analyze": "화면의 모든 인물을 찾아 추적", "cards": "추적한 인물마다 한 장의 카드",
        "mode": "얼굴 교체, 모자이크, 검게 가리기, 처리 안 함", "face": "넣을 얼굴 고르기",
        "all": "모든 인물을 한꺼번에 설정",
        "efps": "출력 FPS. 사이 프레임은 보간", "audio": "음성 남기기, 목소리 익명화",
        "line": "프레임을 선화로 만들기", "detail": "선화의 종류(Canny, TEED, Informative Drawings)", "export": "익명화한 동영상 저장",
        "result": "결과를 확인하고 내려받기",
    },
    "es": {
        "titles": ["Abre un vídeo o una imagen", "Analiza a las personas", "Elige cómo anonimizar a cada persona", "Anonimiza"],
        "open": "Abre un archivo (o suéltalo en la página)", "path": "O escribe una ruta de la máquina que ejecuta CAMO",
        "range": "Intervalo que se analiza (Aquí = posición de reproducción)", "fps": "FPS del análisis; las caras se detectan a este ritmo",
        "analyze": "Encuentra y sigue a todas las personas", "cards": "Una tarjeta por persona seguida",
        "mode": "Cambio de cara, mosaico, tapar en negro o no procesar", "face": "Elige la cara que se pondrá",
        "all": "Ajusta a todas las personas a la vez",
        "efps": "FPS de salida; los fotogramas intermedios se interpolan", "audio": "Conserva el audio, anonimiza la voz",
        "line": "Convierte los fotogramas en dibujo de líneas", "detail": "Tipo de dibujo (Canny, TEED, Informative Drawings)", "export": "Escribe el vídeo anonimizado",
        "result": "Previsualiza y descarga el resultado",
    },
}

# 手順ごとに、枠で囲む部品（CSS セレクタ）と吹き出しの文言のキー。
STEPS = [
    [(["label.button:has(#file)"], "open"), (["#localPath", "#openPath"], "path")],
    [(["#rangeStart", "#endHere"], "range"), (["#analysisFps"], "fps"), (["#analyze"], "analyze"), ([".person"], "cards")],
    [([".person select"], "mode"), ([".face-pick"], "face"), (["#allMode"], "all")],
    [(["#exportFps"], "efps"), (["#audioInclude", "#audioAnonymize"], "audio"),
     (["#lineDrawing"], "line"), (["#lineStyle"], "detail"), (["#export"], "export"),
     (["#resultPreview", "#download"], "result")],
]


def boxes(page, selectors):
    """セレクタの部品をまとめて囲む枠（ラベルごと含める）。"""
    found = page.evaluate("""selectors => selectors.map(selector => {
        const element = document.querySelector(selector);
        const target = element.closest('label') || element;
        const r = target.getBoundingClientRect();
        const panel = (target.closest('.panel-body') || target.closest('.panel') || document.body).getBoundingClientRect();
        return [Math.max(r.left, panel.left), Math.max(r.top, panel.top), Math.min(r.right, panel.right), Math.min(r.bottom, panel.bottom)];
    })""", selectors)
    return min(b[0] for b in found), min(b[1] for b in found), max(b[2] for b in found), max(b[3] for b in found)


def annotate(shot, language, step, marks):
    """見出しの帯、番号付きの黄色い枠、画像の下に番号と説明の一覧を描く（UI を説明で隠さない）。"""
    image = Image.open(io.BytesIO(shot)).convert("RGB")
    index = FONT_INDEX[language]
    title_font = ImageFont.truetype(FONT, 26, index=index)
    number_font = ImageFont.truetype(FONT, 17, index=index)
    legend_font = ImageFont.truetype(FONT, 19, index=index)
    columns, line = 2, 38
    rows = -(-len(marks) // columns)
    legend = 18 + rows * line + 8
    canvas = Image.new("RGB", (image.width, BAND + image.height + legend), DARK)
    canvas.paste(image, (0, BAND))
    draw = ImageDraw.Draw(canvas)

    def badge(x, y, number):
        draw.ellipse((x - 14, y - 14, x + 14, y + 14), fill=AMBER, outline=DARK, width=2)
        draw.text((x, y + 1), str(number), font=number_font, fill=DARK, anchor="mm")

    # 見出し：番号の丸と手順の名前
    draw.ellipse((16, 10, 52, 46), fill=AMBER)
    draw.text((34, 28), str(step + 1), font=title_font, fill=DARK, anchor="mm")
    draw.text((66, 28), TEXT[language]["titles"][step], font=title_font, fill=LIGHT, anchor="lm")
    for number, ((x1, y1, x2, y2), _) in enumerate(marks, 1):
        draw.rounded_rectangle((x1 - 5, y1 + BAND - 5, x2 + 5, y2 + BAND + 5), radius=8, outline=AMBER, width=4)
        badge(max(16, x1 - 5), max(BAND + 16, y1 + BAND - 5), number)
    # 画像の下に、番号と説明を2列で並べる
    top = BAND + image.height
    draw.line((0, top, canvas.width, top), fill=AMBER, width=2)
    width = canvas.width // columns
    for number, (_, key) in enumerate(marks, 1):
        column, row = (number - 1) // rows, (number - 1) % rows
        x, y = 24 + column * width, top + 18 + row * line + line / 2 - 4
        badge(x + 14, y, number)
        draw.text((x + 40, y), TEXT[language][key], font=legend_font, fill=LIGHT, anchor="lm")
    return canvas


def run(base, language, browser):
    context = browser.new_context(viewport={"width": 1440, "height": 1120})
    context.add_init_script(f"localStorage.setItem('camo-language', '{language}');"
                            "localStorage.removeItem('camo-split-left'); localStorage.setItem('camo-split-top', '55%');")
    page = context.new_page()
    page.goto(base)
    page.wait_for_selector("#analyze")
    page.set_input_files("#file", str(SAMPLE))
    page.wait_for_selector("#analyze:not([disabled])", timeout=120000)
    page.wait_for_timeout(1500)
    shots = [page.screenshot()]
    marks = [[(boxes(page, s), k) for s, k in STEPS[0]]]

    page.click("#analyze")
    page.wait_for_selector(".person", timeout=300000)
    page.wait_for_timeout(1500)
    shots.append(page.screenshot())
    marks.append([(boxes(page, s), k) for s, k in STEPS[1]])

    page.select_option(".person select", "face_swap")
    page.click(".face-pick")
    page.click(f"#faceGrid button[title]:has(span:text-is('{FACE.rsplit('.', 1)[0]}'))")
    page.wait_for_timeout(1000)
    shots.append(page.screenshot())
    marks.append([(boxes(page, s), k) for s, k in STEPS[2]])

    page.click("#export")
    page.wait_for_selector("#result:not([hidden])", timeout=600000)
    page.wait_for_timeout(2500)
    final = page.screenshot()
    shots.append(final)
    marks.append([(boxes(page, s), k) for s, k in STEPS[3]])

    OUT.mkdir(parents=True, exist_ok=True)
    Image.open(io.BytesIO(final)).convert("RGB").save(OUT / f"camo-interface-{language}.png", optimize=True)
    for step, (shot, mark) in enumerate(zip(shots, marks)):
        annotate(shot, language, step, mark).save(OUT / f"camo-step{step + 1}-{language}.png", optimize=True)
    context.close()
    print(language, "完了")


def main():
    base = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8905"
    languages = sys.argv[2:] or list(TEXT)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        for language in languages:
            run(base, language, browser)
        browser.close()


if __name__ == "__main__":
    main()
