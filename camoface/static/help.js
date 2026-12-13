// Help shown by the "?" buttons: one topic for the whole app and one per panel.
// Each topic has a title and HTML body per language (en, ja, zh, ko, es).

const topics = {
  overview: {
    title: {en: 'How to use CAMO', ja: 'CAMO の使い方', zh: 'CAMO 使用方法', ko: 'CAMO 사용법', es: 'Cómo usar CAMO'},
    body: {
      en: `<h3>Workflow</h3><ol>
<li><b>Video or image</b>: open a file (or drop it on the page, or type a path on the machine running CAMO).</li>
<li><b>Analysis</b>: set the range (start and end, in seconds; <b>Here</b> takes the preview's position) and the FPS, then press <b>Analyze people</b>. CAMO tracks every person and finds their faces in that range.</li>
<li>Choose for each person <b>Face swap</b> (with a face to put in), <b>Mosaic</b>, <b>Blackout</b> or <b>Do not process</b>.</li>
<li><b>Anonymize</b>: set the FPS, the audio and the line drawing, then press <b>Anonymize</b>. Change the settings and anonymize again as often as you like; the analysis is reused.</li></ol>
<h3>Safety</h3><ul>
<li>A face that should be swapped but is not found (or is turned beyond a limit you set) is blacked out in that frame.</li>
<li>Frames in which nobody is detected are blacked out completely.</li></ul>
<h3>Settings</h3><ul>
<li><b>Settings</b> chooses the device (GPU, Apple silicon or CPU), the pose model, the face swap model and the tracking parameters. They are remembered.</li>
<li>Models download on first use. Everything runs on this computer; nothing is uploaded elsewhere.</li>
<li><b>Exit</b> stops CAMO.</li></ul>`,
      ja: `<h3>作業の流れ</h3><ol>
<li><b>動画・画像</b>パネルでファイルを開きます（ページにドロップするか、CAMO を実行しているマシン上のパスを入力しても開けます）。</li>
<li><b>解析</b>パネルで範囲（開始・終了の秒数。<b>現在位置</b>でプレビューの再生位置を入れられます）と FPS を決めて、<b>人物を解析</b>を押します。その範囲で一人ひとりを追跡し、顔も見つけます。</li>
<li>人物ごとに<b>顔の入れ替え</b>（入れ替える顔も選びます）・<b>モザイク</b>・<b>黒塗り</b>・<b>処理しない</b>を選びます。</li>
<li><b>匿名化</b>パネルで FPS・音声・線画を決めて<b>匿名化</b>を押すと、匿名化したファイルを保存します。設定を変えて何度でも匿名化し直せます。解析結果は再利用されます。</li></ol>
<h3>安全のための動作</h3><ul>
<li>入れ替えるはずの顔が見つからないフレーム（顔の向きの上限を設定した場合は、それを超えたフレームも）では、その顔を黒塗りにします。</li>
<li>人物が一人も検出されなかったフレームは、画面全体を黒にします。</li></ul>
<h3>設定</h3><ul>
<li><b>設定</b>では、使うデバイス（GPU・Apple シリコン・CPU）、姿勢推定モデル、顔入れ替えモデル、追跡のパラメータを選べます。設定は記憶されます。</li>
<li>モデルは初回に自動でダウンロードされます。処理はすべてこのコンピュータ上で行われ、外部には送信されません。</li>
<li><b>終了</b>で CAMO を止めます。</li></ul>`,
      zh: `<h3>工作流程</h3><ol>
<li>在<b>视频或图像</b>面板打开文件（也可以拖放到页面上，或输入运行 CAMO 的计算机上的路径）。</li>
<li>在<b>分析</b>面板中设置范围（开始和结束的秒数；<b>当前位置</b>可填入预览的播放位置）和 FPS，然后点击<b>分析人物</b>。CAMO 会在该范围内跟踪每个人并找到其人脸。</li>
<li>为每个人选择<b>换脸</b>（并选择要换上的脸）、<b>马赛克</b>、<b>涂黑</b>或<b>不处理</b>。</li>
<li>在<b>匿名化</b>面板中设置 FPS、音频和线稿，然后点击<b>匿名化</b>保存匿名化文件。可以修改设置后多次重新匿名化，分析结果会被复用。</li></ol>
<h3>安全措施</h3><ul>
<li>如果某帧中找不到需要替换的脸（若设置了脸部朝向上限，超过上限时也是如此），该脸会被涂黑。</li>
<li>未检测到任何人的帧会整体涂黑。</li></ul>
<h3>设置</h3><ul>
<li><b>设置</b>中可选择设备（GPU、Apple 芯片或 CPU）、姿态模型、换脸模型和跟踪参数，设置会被记住。</li>
<li>模型在首次使用时自动下载。所有处理都在本机完成，不会上传到其他地方。</li>
<li><b>退出</b>会停止 CAMO。</li></ul>`,
      ko: `<h3>작업 순서</h3><ol>
<li><b>동영상 또는 이미지</b> 패널에서 파일을 엽니다 (페이지에 끌어다 놓거나 CAMO를 실행하는 컴퓨터의 경로를 입력해도 됩니다).</li>
<li><b>분석</b> 패널에서 범위(시작과 끝의 초. <b>현재 위치</b>로 미리보기의 재생 위치를 넣을 수 있습니다)와 FPS를 정하고 <b>인물 분석</b>을 누릅니다. 그 범위에서 각 인물을 추적하고 얼굴도 찾습니다.</li>
<li>인물마다 <b>얼굴 교체</b> (넣을 얼굴도 선택), <b>모자이크</b>, <b>검게 가리기</b>, <b>처리 안 함</b>을 고릅니다.</li>
<li><b>익명화</b> 패널에서 FPS, 음성, 선화를 정하고 <b>익명화</b>를 누르면 익명화한 파일을 저장합니다. 설정을 바꿔 몇 번이든 다시 익명화할 수 있고, 분석 결과는 재사용됩니다.</li></ol>
<h3>안전을 위한 동작</h3><ul>
<li>교체할 얼굴을 찾지 못한 프레임(얼굴 방향 상한을 정했다면 그것을 넘은 프레임도)에서는 그 얼굴을 검게 가립니다.</li>
<li>인물이 한 명도 검출되지 않은 프레임은 화면 전체를 검게 만듭니다.</li></ul>
<h3>설정</h3><ul>
<li><b>설정</b>에서 장치 (GPU, Apple 실리콘, CPU), 자세 모델, 얼굴 교체 모델, 추적 파라미터를 고릅니다. 설정은 기억됩니다.</li>
<li>모델은 처음 사용할 때 자동으로 내려받습니다. 모든 처리는 이 컴퓨터에서 이루어지며 외부로 전송되지 않습니다.</li>
<li><b>종료</b>를 누르면 CAMO가 멈춥니다.</li></ul>`,
      es: `<h3>Flujo de trabajo</h3><ol>
<li><b>Vídeo o imagen</b>: abre un archivo (o suéltalo en la página, o escribe una ruta del equipo que ejecuta CAMO).</li>
<li><b>Análisis</b>: fija el rango (inicio y fin en segundos; <b>Aquí</b> toma la posición de la vista previa) y los FPS, y pulsa <b>Analizar personas</b>. CAMO sigue a cada persona y encuentra su cara en ese rango.</li>
<li>Elige para cada persona <b>Cambio de cara</b> (con la cara que se pondrá), <b>Mosaico</b>, <b>Tapar en negro</b> o <b>No procesar</b>.</li>
<li><b>Anonimizar</b>: fija los FPS, el audio y el dibujo de líneas, y pulsa <b>Anonimizar</b>. Puedes cambiar los ajustes y anonimizar otra vez; el análisis se reutiliza.</li></ol>
<h3>Seguridad</h3><ul>
<li>Si una cara que debe cambiarse no se encuentra (o supera un límite de giro que hayas fijado), se tapa en negro en ese fotograma.</li>
<li>Los fotogramas sin ninguna persona detectada se ponen completamente en negro.</li></ul>
<h3>Ajustes</h3><ul>
<li><b>Ajustes</b> elige el dispositivo (GPU, Apple silicon o CPU), el modelo de postura, el de cambio de cara y los parámetros de seguimiento. Se recuerdan.</li>
<li>Los modelos se descargan la primera vez. Todo se procesa en este equipo; no se envía nada fuera.</li>
<li><b>Salir</b> detiene CAMO.</li></ul>`,
    },
  },
  media: {
    title: {en: 'Video or image', ja: '動画・画像', zh: '视频或图像', ko: '동영상 또는 이미지', es: 'Vídeo o imagen'},
    body: {
      en: `<ul><li><b>Open file</b> copies the file to CAMO; the result is saved in CAMO's data folder and can be downloaded.</li>
<li>A path typed below opens the file where it is, and the result is saved next to it as <code>name_anonymized.mp4</code>.</li>
<li>Videos are saved as H.264 MP4. Audio can be kept, pitch-shifted or removed.</li></ul>`,
      ja: `<ul><li><b>ファイルを開く</b>はファイルを CAMO にコピーします。結果は CAMO のデータフォルダに保存され、ダウンロードできます。</li>
<li>下の欄にパスを入力すると、ファイルをその場所のまま開き、結果を同じフォルダに <code>名前_anonymized.mp4</code> として保存します。</li>
<li>動画は H.264 の MP4 で保存します。音声はそのまま・ピッチ変更・削除から選べます。</li></ul>`,
      zh: `<ul><li><b>打开文件</b>会把文件复制到 CAMO，结果保存在 CAMO 的数据文件夹中，可以下载。</li>
<li>在下方输入路径时，文件在原位置打开，结果以 <code>名称_anonymized.mp4</code> 保存在同一文件夹。</li>
<li>视频保存为 H.264 MP4。音频可以保留、改变音高或删除。</li></ul>`,
      ko: `<ul><li><b>파일 열기</b>는 파일을 CAMO로 복사합니다. 결과는 CAMO의 데이터 폴더에 저장되며 내려받을 수 있습니다.</li>
<li>아래에 경로를 입력하면 파일을 그 자리에서 열고, 결과를 같은 폴더에 <code>이름_anonymized.mp4</code>로 저장합니다.</li>
<li>동영상은 H.264 MP4로 저장합니다. 음성은 그대로, 음높이 변경, 삭제 중에서 고릅니다.</li></ul>`,
      es: `<ul><li><b>Abrir archivo</b> copia el archivo a CAMO; el resultado se guarda en la carpeta de datos de CAMO y se puede descargar.</li>
<li>Una ruta escrita abajo abre el archivo donde está y guarda el resultado a su lado como <code>nombre_anonymized.mp4</code>.</li>
<li>Los vídeos se guardan como MP4 H.264. El audio se puede conservar, cambiar de tono o quitar.</li></ul>`,
    },
  },
  people: {
    title: {en: 'Analysis', ja: '解析', zh: '分析', ko: '분석', es: 'Análisis'},
    body: {
      en: `<ul><li><b>Start</b> and <b>End</b> (seconds) limit the analysis, and the anonymized video, to part of the video. Empty means the whole video. <b>Here</b> takes the position of the preview.</li>
<li><b>FPS</b> is how many frames per second are analyzed; people and faces are detected in those frames. Default 10 (or the video's own rate if lower). Fewer is faster.</li>
<li>Each card is one tracked person, shown in the frame where they are best visible.</li>
<li><b>Face swap</b> puts a generated face in place of theirs; choose it with <b>Choose a face…</b> and filter by ancestry, gender, age and face shape. <b>Add face image</b> adds your own.</li>
<li><b>Mosaic</b> pixelates the head; the slider sets how many blocks span the face.</li>
<li><b>Everyone</b> applies one setting to all people.</li></ul>`,
      ja: `<ul><li><b>開始</b>と<b>終了</b>（秒）で、解析する範囲（匿名化する範囲でもあります）を動画の一部に絞れます。空欄なら動画全体です。<b>現在位置</b>でプレビューの再生位置を入れられます。</li>
<li><b>FPS</b> は1秒あたりに解析するフレーム数です。人物と顔はこのフレームで検出します。既定は 10（元の動画がそれより低ければ元の値）。少ないほど速くなります。</li>
<li>カードが追跡した一人ひとりです。いちばんよく写っているフレームを表示します。</li>
<li><b>顔の入れ替え</b>は、その人の顔を生成した別人の顔に置き換えます。<b>顔を選択…</b>で、ルーツ・性別・年齢・顔の形で絞り込んで選べます。<b>顔画像を追加</b>で自分の画像も追加できます。</li>
<li><b>モザイク</b>は頭部をモザイクにします。スライダーで顔の横方向のブロック数を決めます。</li>
<li><b>全員</b>で、全員に同じ設定をまとめて適用できます。</li></ul>`,
      zh: `<ul><li><b>开始</b>和<b>结束</b>（秒）可把分析范围（也是匿名化范围）限制在视频的一部分。留空表示整个视频。<b>当前位置</b>可填入预览的播放位置。</li>
<li><b>FPS</b> 是每秒分析的帧数，人物和人脸在这些帧中检测。默认 10（原视频更低时取原值）。越少越快。</li>
<li>每张卡片对应一个被跟踪的人，显示其最清楚的一帧。</li>
<li><b>换脸</b>会把此人的脸换成生成的脸；点击<b>选择脸…</b>，可按祖源、性别、年龄和脸型筛选。<b>添加人脸图像</b>可加入自己的图像。</li>
<li><b>马赛克</b>会给头部打码，滑块设置脸部横向的块数。</li>
<li><b>所有人</b>可以一次性为所有人应用同一设置。</li></ul>`,
      ko: `<ul><li><b>시작</b>과 <b>끝</b>(초)으로 분석 범위(익명화 범위이기도 합니다)를 동영상의 일부로 좁힐 수 있습니다. 비워 두면 동영상 전체입니다. <b>현재 위치</b>로 미리보기의 재생 위치를 넣습니다.</li>
<li><b>FPS</b>는 1초에 분석할 프레임 수로, 인물과 얼굴은 이 프레임에서 검출합니다. 기본값 10(원본이 더 낮으면 원본 값). 적을수록 빠릅니다.</li>
<li>카드 하나가 추적한 인물 한 명입니다. 가장 잘 보이는 프레임을 표시합니다.</li>
<li><b>얼굴 교체</b>는 그 사람의 얼굴을 생성한 다른 얼굴로 바꿉니다. <b>얼굴 선택…</b>에서 조상 계통, 성별, 나이, 얼굴형으로 걸러 고를 수 있고, <b>얼굴 이미지 추가</b>로 직접 준비한 이미지도 넣을 수 있습니다.</li>
<li><b>모자이크</b>는 머리 부분을 모자이크 처리합니다. 슬라이더로 얼굴 가로 칸 수를 정합니다.</li>
<li><b>전원</b>으로 모든 인물에 같은 설정을 한 번에 적용합니다.</li></ul>`,
      es: `<ul><li><b>Inicio</b> y <b>Fin</b> (segundos) limitan el análisis, y el vídeo anonimizado, a una parte del vídeo. Vacío: todo el vídeo. <b>Aquí</b> toma la posición de la vista previa.</li>
<li><b>FPS</b> son los fotogramas por segundo que se analizan; personas y caras se detectan en ellos. Por defecto 10 (o el del vídeo si es menor). Menos es más rápido.</li>
<li>Cada tarjeta es una persona seguida, mostrada en el fotograma donde mejor se ve.</li>
<li><b>Cambio de cara</b> pone una cara generada en lugar de la suya; elígela con <b>Elegir una cara…</b> y filtra por ascendencia, género, edad y forma de la cara. <b>Añadir imagen de cara</b> añade las tuyas.</li>
<li><b>Mosaico</b> pixela la cabeza; el control fija cuántos bloques cubren la cara.</li>
<li><b>Todos</b> aplica un mismo ajuste a todas las personas.</li></ul>`,
    },
  },
  export: {
    title: {en: 'Anonymize', ja: '匿名化', zh: '匿名化', ko: '익명화', es: 'Anonimizar'},
    body: {
      en: `<ul><li><b>FPS</b> is the frame rate of the anonymized video, which contains only anonymized frames. Default 10. Above the analysis FPS, the positions of people and faces in between are interpolated.</li>
<li><b>Include audio</b> keeps the sound of the range; the <b>Voice pitch</b> slider raises the voice (right) or lowers it (left) by up to 12 semitones to make it harder to recognize; in the middle (0) the voice is left unchanged. The whole voice is resampled, so its timbre changes with the pitch.</li>
<li><b>Line drawing</b> turns every frame into black lines on white after each person's anonymization. <b>Style</b>: <b>Canny</b> draws the edges of the whole frame and is fast. <b>TEED</b> (clean outlines) and <b>Informative Drawings</b> (sketch-like, more detail) are learned models that keep gaze and expression; they draw only around the people and leave the rest white (<b>Background too</b> draws the whole frame, so the surroundings stay visible, but takes longer), download their model on first use, and are slow without a GPU. Faces stay recognizable to some degree, so combine it with face swap or mosaic.</li>
<li>The summary shows the frames, the people found, the gaps filled between detections and the frames that are blacked out because nobody was found.</li>
<li>After anonymizing, check the result. Warnings tell how often a face could not be swapped and was blacked out instead.</li>
<li><b>Finish and clear cache</b> deletes the analysis results and any uploaded copy. The anonymized file is kept.</li></ul>`,
      ja: `<ul><li><b>FPS</b> は匿名化した動画の1秒あたりのフレーム数です。動画には匿名化したフレームだけを使います。既定は 10。解析の FPS より大きいときは、間のフレームの人物と顔の位置を補間します。</li>
<li><b>音声を含める</b>で範囲内の音声を残し、<b>声の高さ</b>のスライダーを右に動かすと高く、左に動かすと低くなり、誰の声か分かりにくくなります（最大 12 半音）。真ん中（0）では声を変えません。声全体をリサンプリングするので、高さと一緒に声質も変わります。</li>
<li><b>線画にする</b>と、人物ごとの匿名化のあとで、全フレームを白地に黒い線の線画にします。<b>種類</b>：<b>Canny</b> は画面全体の輪郭を描き、速く処理できます。<b>TEED</b>（すっきりした輪郭）と <b>Informative Drawings</b>（スケッチ風で細かい）は学習済みのモデルで、視線や表情が残ります。人物の周りだけを線画にしてほかは白にします（<b>背景も描く</b>をオンにすると画面全体を描くので、周りの様子も残りますが、時間が長くかかります）。初回にモデルをダウンロードします。GPU がないと時間がかかります。顔はある程度見分けられるので、顔の入れ替えやモザイクと組み合わせてください。</li>
<li>概要には、フレーム数、見つかった人物の数、検出の途切れを補完した数、人物が見つからず黒にしたフレーム数を表示します。</li>
<li>匿名化したら結果を確認してください。顔を入れ替えられず黒塗りにした回数は警告に表示されます。</li>
<li><b>完了してキャッシュを削除</b>で、解析結果とアップロードしたコピーを削除します。匿名化したファイルは残ります。</li></ul>`,
      zh: `<ul><li><b>FPS</b> 是匿名化视频的帧率，视频只使用匿名化后的帧。默认 10。高于分析 FPS 时，中间帧的人物和人脸位置会被插值。</li>
<li><b>包含音频</b>保留该范围的声音，<b>声音音高</b>滑块向右升高声音、向左降低声音，使声音更难被认出（最多 12 个半音）；在中间（0）时不改变声音。整段声音会被重新采样，因此音色也会随音高一起改变。</li>
<li><b>转为线稿</b>会在逐人匿名化之后，把所有帧变成白底黑线。<b>类型</b>：<b>Canny</b> 描绘整个画面的边缘，速度快。<b>TEED</b>（干净的轮廓）和 <b>Informative Drawings</b>（素描风格，更细致）是训练好的模型，能保留视线和表情；只在人物周围绘制，其余为白色（打开<b>也绘制背景</b>后绘制整个画面，周围环境也会保留，但耗时更长），首次使用时下载模型，没有 GPU 时较慢。脸部仍可在一定程度上被辨认，请与换脸或马赛克一起使用。</li>
<li>概要显示帧数、找到的人数、补全的检测间隔数，以及因未检测到人而涂黑的帧数。</li>
<li>匿名化后请检查结果。警告会显示有多少次无法换脸而改为涂黑。</li>
<li><b>完成并清除缓存</b>会删除分析结果和上传的副本，匿名化后的文件会保留。</li></ul>`,
      ko: `<ul><li><b>FPS</b>는 익명화한 동영상의 프레임 수이며, 동영상에는 익명화한 프레임만 씁니다. 기본값 10. 분석 FPS보다 크면 사이 프레임의 인물과 얼굴 위치를 보간합니다.</li>
<li><b>음성 포함</b>으로 범위의 소리를 남기고, <b>목소리 높이</b> 슬라이더를 오른쪽으로 옮기면 높아지고 왼쪽으로 옮기면 낮아져 누구 목소리인지 알아보기 어려워집니다(최대 12반음). 가운데(0)에서는 목소리를 바꾸지 않습니다. 목소리 전체를 리샘플링하므로 높이와 함께 음색도 바뀝니다.</li>
<li><b>선화로 만들기</b>는 인물별 익명화 뒤에 모든 프레임을 흰 바탕에 검은 선으로 만듭니다. <b>종류</b>: <b>Canny</b>는 화면 전체의 윤곽을 그리며 빠릅니다. <b>TEED</b>(깔끔한 윤곽)와 <b>Informative Drawings</b>(스케치풍, 더 세밀함)는 학습된 모델로 시선과 표정이 남습니다. 인물 주변만 그리고 나머지는 흰색으로 두며(<b>배경도 그리기</b>를 켜면 화면 전체를 그려 주변 모습도 남지만 시간이 더 걸립니다), 처음 쓸 때 모델을 내려받고, GPU가 없으면 오래 걸립니다. 얼굴을 어느 정도 알아볼 수 있으므로 얼굴 교체나 모자이크와 함께 쓰세요.</li>
<li>요약에는 프레임 수, 찾은 인물 수, 검출 사이를 보간한 수, 인물이 없어 검게 만든 프레임 수가 표시됩니다.</li>
<li>익명화한 뒤 결과를 확인하세요. 얼굴을 교체하지 못해 검게 가린 횟수는 경고로 표시됩니다.</li>
<li><b>완료하고 캐시 삭제</b>는 분석 결과와 업로드한 사본을 삭제합니다. 익명화한 파일은 남습니다.</li></ul>`,
      es: `<ul><li><b>FPS</b> es la frecuencia del vídeo anonimizado, que solo contiene fotogramas anonimizados. Por defecto 10. Por encima de los FPS del análisis, las posiciones de personas y caras intermedias se interpolan.</li>
<li><b>Incluir audio</b> conserva el sonido del rango; el control <b>Tono de voz</b> sube la voz (derecha) o la baja (izquierda) hasta 12 semitonos para que sea más difícil de reconocer; en el centro (0) la voz no cambia. Se remuestrea toda la voz, así que el timbre cambia con el tono.</li>
<li><b>Dibujo de líneas</b> convierte cada fotograma en líneas negras sobre blanco tras anonimizar a cada persona. <b>Estilo</b>: <b>Canny</b> dibuja los bordes de todo el fotograma y es rápido. <b>TEED</b> (contornos limpios) e <b>Informative Drawings</b> (tipo boceto, más detalle) son modelos entrenados que conservan la mirada y la expresión; solo dibujan alrededor de las personas y dejan el resto en blanco (<b>También el fondo</b> dibuja todo el fotograma, con el entorno visible, pero tarda más), descargan su modelo la primera vez y son lentos sin GPU. Las caras siguen siendo reconocibles en parte; combínalo con cambio de cara o mosaico.</li>
<li>El resumen muestra los fotogramas, las personas encontradas, los huecos rellenados entre detecciones y los fotogramas en negro porque no se encontró a nadie.</li>
<li>Tras anonimizar, revisa el resultado. Los avisos indican cuántas veces una cara no pudo cambiarse y se tapó en negro.</li>
<li><b>Terminar y borrar la caché</b> elimina el análisis y la copia subida. El archivo anonimizado se conserva.</li></ul>`,
    },
  },
};

export function showHelp(dialog, topic, language) {
  const entry = topics[topic] || topics.overview;
  dialog.querySelector('#helpTitle').textContent = entry.title[language] || entry.title.en;
  dialog.querySelector('#helpBody').innerHTML = entry.body[language] || entry.body.en;
  dialog.showModal();
}
