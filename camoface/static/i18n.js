// English source | Japanese | Simplified Chinese | Korean | Spanish
const messages = `
Language|言語|语言|언어|Idioma
Help|ヘルプ|帮助|도움말|Ayuda
Close|閉じる|关闭|닫기|Cerrar
Resize|サイズを変更|调整大小|크기 조절|Cambiar tamaño
Drag to resize · double-click to reset|ドラッグでサイズ変更 · ダブルクリックで元に戻す|拖动调整大小 · 双击还原|드래그해 크기 조절 · 더블클릭하면 초기화|Arrastra para cambiar el tamaño · doble clic para restablecer
Analyze people|人物を解析|分析人物|인물 분석|Analizar personas
Find and track the people in the video or image|動画や画像に写っている人物を見つけて追跡します|查找并跟踪视频或图像中的人物|동영상이나 이미지 속 인물을 찾아 추적합니다|Encontrar y seguir a las personas del vídeo o la imagen
Stop|中止|停止|중지|Detener
Stop the running analysis or anonymization|実行中の解析や匿名化を止める|停止正在进行的分析或匿名化|진행 중인 분석이나 익명화 중지|Detener el análisis o la anonimización en curso
Stopped|中止しました|已停止|중지됨|Detenido
Settings|設定|设置|설정|Ajustes
Device, models and tracking|デバイス・モデル・追跡の設定|设备、模型和跟踪|장치, 모델, 추적|Dispositivo, modelos y seguimiento
Exit|終了|退出|종료|Salir
Stop CAMO|CAMO を停止|停止 CAMO|CAMO 중지|Detener CAMO
Stop CAMO?|CAMO を終了しますか？|是否停止 CAMO？|CAMO를 종료할까요?|¿Detener CAMO?
CAMO stopped. You can close this tab.|CAMO を終了しました。このタブを閉じられます。|CAMO 已停止。可以关闭此标签页。|CAMO가 종료되었습니다. 이 탭을 닫아도 됩니다.|CAMO se ha detenido. Puedes cerrar esta pestaña.
Drop a video or image to open it|動画や画像をドロップして開く|拖放视频或图像以打开|동영상이나 이미지를 끌어다 놓아 열기|Suelta un vídeo o una imagen para abrirlo
Video or image|動画・画像|视频或图像|동영상 또는 이미지|Vídeo o imagen
Open file|ファイルを開く|打开文件|파일 열기|Abrir archivo
Choose a video or image on this computer|このコンピュータの動画や画像を選ぶ|选择此计算机上的视频或图像|이 컴퓨터의 동영상이나 이미지 선택|Elegir un vídeo o una imagen de este equipo
Or a path on the machine running CAMO, e.g. /data/video.mp4|または CAMO を実行しているマシン上のパス（例：/data/video.mp4）|或运行 CAMO 的计算机上的路径，例如 /data/video.mp4|또는 CAMO를 실행하는 컴퓨터의 경로 (예: /data/video.mp4)|O una ruta del equipo que ejecuta CAMO, p. ej. /data/video.mp4
Local file path|ローカルのファイルパス|本地文件路径|로컬 파일 경로|Ruta del archivo local
Open|開く|打开|열기|Abrir
Open a video or image to begin. You can also drop it here.|動画か画像を開いて始めます。ここにドロップしても開けます。|打开视频或图像即可开始，也可以拖放到这里。|동영상이나 이미지를 열어 시작하세요. 여기에 끌어다 놓아도 됩니다.|Abre un vídeo o una imagen para empezar. También puedes soltarlo aquí.
{name} · results are saved in {folder}|{name} · 結果は {folder} に保存されます|{name} · 结果保存在 {folder}|{name} · 결과는 {folder}에 저장됩니다|{name} · los resultados se guardan en {folder}
Opened. Press Analyze people.|開きました。「人物を解析」を押してください。|已打开。请点击“分析人物”。|열었습니다. ‘인물 분석’을 누르세요.|Abierto. Pulsa Analizar personas.
Uploading {name}|{name} をアップロード中|正在上传 {name}|{name} 업로드 중|Subiendo {name}
The upload was interrupted.|アップロードが中断されました。|上传已中断。|업로드가 중단되었습니다.|La subida se interrumpió.
Everyone|全員|所有人|전원|Todos
Setting for everyone|全員に同じ設定を適用|为所有人设置|전원에게 같은 설정 적용|Ajuste para todos
Choose…|選択…|选择…|선택…|Elegir…
Face swap|顔の入れ替え|换脸|얼굴 교체|Cambio de cara
Mosaic|モザイク|马赛克|모자이크|Mosaico
Blackout|黒塗り|涂黑|검게 가리기|Tapar en negro
Do not process|処理しない|不处理|처리 안 함|No procesar
Press Analyze people to find the people to anonymize.|「人物を解析」を押すと、匿名化する人物が表示されます。|点击“分析人物”以找到需要匿名化的人物。|‘인물 분석’을 누르면 익명화할 인물이 표시됩니다.|Pulsa Analizar personas para encontrar a quién anonimizar.
No people were detected.|人物が検出されませんでした。|未检测到人物。|인물이 검출되지 않았습니다.|No se detectó a ninguna persona.
Choose how to anonymize each person, then press Anonymize.|人物ごとに匿名化の方法を選んでから「匿名化」を押してください。|为每个人选择匿名化方式，然后点击“匿名化”。|인물마다 익명화 방법을 고른 뒤 ‘익명화’를 누르세요.|Elige cómo anonimizar a cada persona y pulsa Anonimizar.
Person #{id}|人物 #{id}|人物 #{id}|인물 #{id}|Persona #{id}
{count} frames|{count} フレーム|{count} 帧|{count}프레임|{count} fotogramas
Anonymization for person #{id}|人物 #{id} の匿名化|人物 #{id} 的匿名化|인물 #{id}의 익명화|Anonimización de la persona #{id}
Choose the face to put in|入れ替える顔を選ぶ|选择要换上的脸|넣을 얼굴 선택|Elegir la cara que se pondrá
Choose a face…|顔を選択…|选择脸…|얼굴 선택…|Elegir una cara…
Mosaic blocks across the face: {count}|顔の横方向のモザイク数：{count}|脸部横向马赛克块数：{count}|얼굴 가로 모자이크 칸 수: {count}|Bloques de mosaico a lo ancho de la cara: {count}
Anonymize|匿名化|匿名化|익명화|Anonimizar
Write the anonymized file with the settings above|上の設定で匿名化したファイルを保存する|按上述设置保存匿名化文件|위 설정으로 익명화한 파일 저장|Guardar el archivo anonimizado con estos ajustes
Size|サイズ|尺寸|크기|Tamaño
FPS|FPS|FPS|FPS|FPS
Filled gaps|補完した検出|补全的检测|보간한 검출|Huecos rellenados
Frames without people (blacked out)|人物のいないフレーム（黒塗り）|无人帧（涂黑）|인물이 없는 프레임 (검게 가림)|Fotogramas sin personas (en negro)
Saved to|保存先|保存位置|저장 위치|Guardado en
Download|ダウンロード|下载|다운로드|Descargar
Finish and clear cache|完了してキャッシュを削除|完成并清除缓存|완료하고 캐시 삭제|Terminar y borrar la caché
Delete the analysis results and the uploaded copy; the anonymized file is kept|解析結果とアップロードしたコピーを削除します。匿名化したファイルは残ります|删除分析结果和上传的副本，匿名化后的文件会保留|분석 결과와 업로드한 사본을 삭제합니다. 익명화한 파일은 남습니다|Borra el análisis y la copia subida; el archivo anonimizado se conserva
To change the result, adjust the settings and anonymize again. The analysis is reused.|結果を変えたいときは、設定を変えてもう一度匿名化してください。解析結果は再利用されます。|如需修改结果，调整设置后重新匿名化即可，分析结果会被复用。|결과를 바꾸려면 설정을 고친 뒤 다시 익명화하세요. 분석 결과는 재사용됩니다.|Para cambiar el resultado, ajusta y anonimiza de nuevo. El análisis se reutiliza.
Choose a face for person #{id}.|人物 #{id} の顔を選んでください。|请为人物 #{id} 选择脸。|인물 #{id}의 얼굴을 선택하세요.|Elige una cara para la persona #{id}.
{count} faces to swap were not found and were blacked out.|入れ替える顔が {count} 回見つからず、黒塗りにしました。|有 {count} 次未找到要替换的脸，已涂黑。|교체할 얼굴을 {count}번 찾지 못해 검게 가렸습니다.|{count} caras para cambiar no se encontraron y se taparon en negro.
{count} faces were turned too far to swap and were blacked out.|顔の向きが大きすぎて入れ替えられなかった {count} 回は黒塗りにしました。|有 {count} 次脸部转向过大无法替换，已涂黑。|얼굴이 너무 돌아가 교체할 수 없었던 {count}번은 검게 가렸습니다.|{count} caras estaban demasiado giradas y se taparon en negro.
Saved.|保存しました。|已保存。|저장했습니다.|Guardado.
The cache was cleared. The anonymized file was kept.|キャッシュを削除しました。匿名化したファイルは残っています。|已清除缓存，匿名化后的文件已保留。|캐시를 삭제했습니다. 익명화한 파일은 남아 있습니다.|Se borró la caché. El archivo anonimizado se conservó.
Device|デバイス|设备|장치|Dispositivo
Device for tracking and face swap|追跡と顔の入れ替えに使うデバイス|用于跟踪和换脸的设备|추적과 얼굴 교체에 쓸 장치|Dispositivo para el seguimiento y el cambio de cara
Refresh|更新|刷新|새로 고침|Actualizar
Update the load of each device|各デバイスの負荷を更新|更新各设备的负载|각 장치의 부하 갱신|Actualizar la carga de cada dispositivo
{name} — load {usage}%, memory {used}/{total} MiB|{name} — 使用率 {usage}%、メモリ {used}/{total} MiB|{name} — 负载 {usage}%，显存 {used}/{total} MiB|{name} — 사용률 {usage}%, 메모리 {used}/{total} MiB|{name} — carga {usage} %, memoria {used}/{total} MiB
{name} — load {usage}%, memory {memory}%|{name} — 使用率 {usage}%、メモリ {memory}%|{name} — 负载 {usage}%，内存 {memory}%|{name} — 사용률 {usage}%, 메모리 {memory}%|{name} — carga {usage} %, memoria {memory} %
Without a GPU, expect about a second per frame with face swap.|GPU がない場合、顔の入れ替えありで 1 フレームあたり約 1 秒かかります。|没有 GPU 时，带换脸的处理每帧约需 1 秒。|GPU가 없으면 얼굴 교체 시 프레임당 약 1초가 걸립니다.|Sin GPU, cuenta con un segundo por fotograma con cambio de cara.
On Apple silicon, face models run through Core ML and tracking on the GPU.|Apple シリコンでは、顔のモデルは Core ML で、追跡は GPU で動きます。|在 Apple 芯片上，人脸模型通过 Core ML 运行，跟踪在 GPU 上运行。|Apple 실리콘에서는 얼굴 모델이 Core ML로, 추적이 GPU에서 실행됩니다.|En Apple silicon, los modelos de cara usan Core ML y el seguimiento la GPU.
Pose model|姿勢推定モデル|姿态模型|자세 모델|Modelo de postura
Model|モデル|模型|모델|Modelo
Nano — fastest|Nano — 最速|Nano — 最快|Nano — 가장 빠름|Nano — el más rápido
Small — fast|Small — 速い|Small — 快|Small — 빠름|Small — rápido
Medium — balanced|Medium — 速さと精度のバランス|Medium — 速度与精度均衡|Medium — 속도와 정확도 균형|Medium — equilibrado
Large — accurate|Large — 高精度|Large — 高精度|Large — 정확함|Large — preciso
X-Large — most accurate, slowest|X-Large — 最高精度・最も遅い|X-Large — 最精确、最慢|X-Large — 가장 정확·가장 느림|X-Large — el más preciso y el más lento
Custom: {name}|カスタム：{name}|自定义：{name}|사용자 지정: {name}|Personalizado: {name}
Speed|速さ|速度|속도|Velocidad
Accuracy|精度|精度|정확도|Precisión
Face swap model|顔入れ替えモデル|换脸模型|얼굴 교체 모델|Modelo de cambio de cara
Max face yaw (°)|顔の左右の向きの上限（°）|脸部左右转角上限（°）|얼굴 좌우 회전 상한 (°)|Giro lateral máximo de la cara (°)
Max face pitch (°)|顔の上下の向きの上限（°）|脸部上下转角上限（°）|얼굴 상하 회전 상한 (°)|Inclinación máxima de la cara (°)
Face detection size|顔検出の解像度|人脸检测尺寸|얼굴 검출 해상도|Resolución de detección de caras
640 — faster|640 — 速い|640 — 较快|640 — 빠름|640 — más rápido
1280 — finds small faces|1280 — 小さい顔も見つける|1280 — 能找到小脸|1280 — 작은 얼굴도 찾음|1280 — encuentra caras pequeñas
Custom face swap model file (optional)|顔入れ替えモデルのファイルを指定（任意）|自定义换脸模型文件（可选）|얼굴 교체 모델 파일 지정 (선택)|Archivo de modelo de cambio de cara (opcional)
Faces turned further than the limits, and faces that are not found, are blacked out. HyperSwap weights use the ResearchRAIL license; InSwapper is for non-commercial research.|上限より大きく向いた顔と、見つからなかった顔は黒塗りにします。HyperSwap の重みは ResearchRAIL ライセンス、InSwapper は非商用の研究用です。|转向超过上限的脸和未找到的脸会被涂黑。HyperSwap 权重采用 ResearchRAIL 许可，InSwapper 仅限非商业研究。|상한보다 많이 돌아간 얼굴과 찾지 못한 얼굴은 검게 가립니다. HyperSwap 가중치는 ResearchRAIL 라이선스, InSwapper는 비상업적 연구용입니다.|Las caras más giradas que el límite y las no encontradas se tapan en negro. HyperSwap usa la licencia ResearchRAIL; InSwapper es solo para investigación no comercial.
Person tracking|人物の追跡|人物跟踪|인물 추적|Seguimiento de personas
Tracker|トラッカー|跟踪器|추적기|Rastreador
Detection confidence|検出の信頼度|检测置信度|검출 신뢰도|Confianza de detección
NMS IoU|NMS IoU|NMS IoU|NMS IoU|IoU de NMS
Input size|入力サイズ|输入尺寸|입력 크기|Tamaño de entrada
Track high threshold|追跡の高しきい値|跟踪高阈值|추적 상한 임계값|Umbral alto de seguimiento
Track low threshold|追跡の低しきい値|跟踪低阈值|추적 하한 임계값|Umbral bajo de seguimiento
New track threshold|新規トラックのしきい値|新轨迹阈值|새 트랙 임계값|Umbral de nueva pista
Track buffer (frames)|見失っても保持するフレーム数|跟踪缓冲（帧）|추적 버퍼 (프레임)|Búfer de seguimiento (fotogramas)
Match threshold|対応付けのしきい値|匹配阈值|매칭 임계값|Umbral de asociación
Restore defaults|初期設定に戻す|恢复默认|기본값으로 되돌리기|Restablecer
Done|完了|完成|완료|Listo
Choose a face|顔を選ぶ|选择脸|얼굴 선택|Elegir una cara
Ancestry|ルーツ|祖源|조상 계통|Ascendencia
Gender|性別|性别|성별|Género
Age|年齢|年龄|나이|Edad
Face shape|顔の形|脸型|얼굴형|Forma de la cara
All|すべて|全部|전체|Todas
Add face image|顔画像を追加|添加人脸图像|얼굴 이미지 추가|Añadir imagen de cara
Add your own face image to the list|自分で用意した顔画像を一覧に追加|将自己的人脸图像添加到列表|직접 준비한 얼굴 이미지를 목록에 추가|Añadir tu propia imagen de cara a la lista
{shown} of {total} faces|{total} 件中 {shown} 件の顔|共 {total} 张脸，显示 {shown} 张|얼굴 {total}개 중 {shown}개|{shown} de {total} caras
East Asian|東アジア|东亚|동아시아|Asia oriental
Southeast Asian|東南アジア|东南亚|동남아시아|Sudeste asiático
South Asian|南アジア|南亚|남아시아|Asia meridional
Middle Eastern or North African|中東・北アフリカ|中东或北非|중동·북아프리카|Oriente Medio o norte de África
Sub-Saharan African|サハラ以南のアフリカ|撒哈拉以南非洲|사하라 이남 아프리카|África subsahariana
European|ヨーロッパ|欧洲|유럽|Europa
Latin American|ラテンアメリカ|拉丁美洲|라틴아메리카|Latinoamérica
Pacific Islander|太平洋諸島・オセアニア先住民|太平洋岛民|태평양 도서·오세아니아 원주민|Islas del Pacífico
Male|男性|男性|남성|Hombre
Female|女性|女性|여성|Mujer
{age} years|{age} 歳|{age} 岁|{age}세|{age} años
Oval|卵型|椭圆形|계란형|Ovalada
Round|丸型|圆形|둥근형|Redonda
Square|四角型|方形|각진형|Cuadrada
Oblong|面長|长形|긴 얼굴형|Alargada
Heart-shaped|逆三角形（ハート型）|心形|하트형|De corazón
Diamond-shaped|ひし形|菱形|다이아몬드형|De diamante
No face images were found. Add some in Choose a face, or put them in {folder}.|顔画像が見つかりません。「顔を選ぶ」で追加するか、{folder} に置いてください。|未找到人脸图像。请在“选择脸”中添加，或放到 {folder}。|얼굴 이미지가 없습니다. ‘얼굴 선택’에서 추가하거나 {folder}에 넣으세요.|No hay imágenes de caras. Añádelas en Elegir una cara o ponlas en {folder}.
Queued|待機中|排队中|대기 중|En cola
Loading the pose model|姿勢推定モデルを読み込み中|正在加载姿态模型|자세 모델을 불러오는 중|Cargando el modelo de postura
Downloading the pose model {percent}%|姿勢推定モデルをダウンロード中 {percent}%|正在下载姿态模型 {percent}%|자세 모델 다운로드 중 {percent}%|Descargando el modelo de postura {percent} %
Analyzing people|人物を解析中|正在分析人物|인물 분석 중|Analizando personas
Analyzing people {done}/{total}|人物を解析中 {done}/{total}|正在分析人物 {done}/{total}|인물 분석 중 {done}/{total}|Analizando personas {done}/{total}
Analysis complete|解析が完了しました|分析完成|분석 완료|Análisis terminado
Loading the face models|顔のモデルを読み込み中|正在加载人脸模型|얼굴 모델을 불러오는 중|Cargando los modelos de cara
Downloading face models {percent}%|顔のモデルをダウンロード中 {percent}%|正在下载人脸模型 {percent}%|얼굴 모델 다운로드 중 {percent}%|Descargando los modelos de cara {percent} %
Anonymizing frames {done}/{total}|フレームを匿名化中 {done}/{total}|正在匿名化帧 {done}/{total}|프레임 익명화 중 {done}/{total}|Anonimizando fotogramas {done}/{total}
Encoding the video|動画をエンコード中|正在编码视频|동영상 인코딩 중|Codificando el vídeo
Anonymization complete|匿名化が完了しました|匿名化完成|익명화 완료|Anonimización terminada
Used for both analysis and anonymization. A GPU (NVIDIA or Apple silicon) is much faster than the CPU.|解析と匿名化の両方に使います。GPU（NVIDIA または Apple シリコン）は CPU よりずっと高速です。|用于分析和匿名化。GPU（NVIDIA 或 Apple 芯片）比 CPU 快得多。|분석과 익명화에 모두 사용합니다. GPU(NVIDIA 또는 Apple 실리콘)가 CPU보다 훨씬 빠릅니다.|Se usa para el análisis y la anonimización. Una GPU (NVIDIA o Apple silicon) es mucho más rápida que la CPU.
Finds and tracks people. Applied with Analyze people. Larger models miss fewer people but are slower.|人物を見つけて追跡するモデルです。「人物を解析」で使われます。大きいモデルほど見落としが減りますが、遅くなります。|用于查找并跟踪人物，在“分析人物”时生效。模型越大漏检越少，但速度越慢。|인물을 찾아 추적하는 모델입니다. ‘인물 분석’에 적용됩니다. 큰 모델일수록 놓치는 인물이 줄지만 느려집니다.|Encuentra y sigue a las personas. Se aplica con Analizar personas. Los modelos grandes omiten menos personas, pero son más lentos.
Applied with Anonymize. The analysis is reused, so you can change these and anonymize again.|「匿名化」で使われます。解析結果は再利用されるので、変更してそのまま匿名化し直せます。|在“匿名化”时生效。分析结果会被复用，修改后可直接重新匿名化。|‘익명화’에 적용됩니다. 분석 결과는 재사용되므로 바꾼 뒤 바로 다시 익명화할 수 있습니다.|Se aplica con Anonimizar. El análisis se reutiliza, así que puedes cambiarlo y anonimizar de nuevo.
Model that replaces each face. HyperSwap is sharper; 1a, 1b and 1c differ slightly in look.|顔を入れ替えるモデルです。HyperSwap のほうが鮮明です。1a・1b・1c は仕上がりが少しずつ違います。|用于替换人脸的模型。HyperSwap 更清晰；1a、1b、1c 的效果略有不同。|얼굴을 바꾸는 모델입니다. HyperSwap이 더 선명하며, 1a·1b·1c는 결과가 조금씩 다릅니다.|Modelo que reemplaza cada cara. HyperSwap es más nítido; 1a, 1b y 1c difieren ligeramente en el aspecto.
An ONNX file of the same type as the model chosen above. Leave empty to use the built-in model.|上で選んだモデルと同じ種類の ONNX ファイルです。空欄なら内蔵のモデルを使います。|与上方所选模型同类型的 ONNX 文件。留空则使用内置模型。|위에서 고른 모델과 같은 종류의 ONNX 파일입니다. 비워 두면 내장 모델을 사용합니다.|Un archivo ONNX del mismo tipo que el modelo elegido arriba. Déjalo vacío para usar el modelo incluido.
Applied with Analyze people. Change these only when people are missed or their numbers switch.|「人物を解析」で使われます。人物の見落としや番号の入れ替わりがあるときだけ変更してください。|在“分析人物”时生效。仅在漏检人物或编号互换时修改。|‘인물 분석’에 적용됩니다. 인물을 놓치거나 번호가 뒤바뀔 때만 바꾸세요.|Se aplica con Analizar personas. Cámbialo solo si se pierden personas o se intercambian sus números.
How detections are linked across frames. ByteTrack is fast; BoT-SORT also follows camera motion.|フレーム間で検出をつなぐ方法です。ByteTrack は高速、BoT-SORT はカメラの動きも考慮します。|跨帧关联检测结果的方法。ByteTrack 速度快；BoT-SORT 还会考虑镜头运动。|프레임 사이에서 검출을 잇는 방법입니다. ByteTrack은 빠르고, BoT-SORT는 카메라 움직임도 고려합니다.|Cómo se enlazan las detecciones entre fotogramas. ByteTrack es rápido; BoT-SORT también sigue el movimiento de la cámara.
Lower finds more people, including false ones. Default 0.25.|低くすると多くの人物を見つけますが、誤検出も増えます。既定は 0.25。|调低可检出更多人物，但误检也会增加。默认 0.25。|낮추면 더 많은 인물을 찾지만 오검출도 늘어납니다. 기본값 0.25.|Un valor bajo encuentra más personas, también falsas. Por defecto 0,25.
Overlap above which two boxes count as one person. Raise it when people stand close together. Default 0.45.|2つの枠がこれ以上重なると同一人物とみなします。人物が近くにいるときは大きくしてください。既定は 0.45。|两个框重叠超过此值即视为同一人。人物站得很近时请调高。默认 0.45。|두 상자가 이 이상 겹치면 같은 인물로 봅니다. 인물끼리 가까이 있으면 높이세요. 기본값 0.45.|Solapamiento a partir del cual dos cajas cuentan como una persona. Súbelo si hay personas muy juntas. Por defecto 0,45.
Image size for person detection. Larger finds small or distant people but is slower. Default 640.|人物検出に使う画像サイズです。大きいほど小さい人物や遠くの人物を見つけますが、遅くなります。既定は 640。|人物检测使用的图像尺寸。越大越能检出小或远处的人物，但速度越慢。默认 640。|인물 검출에 쓰는 이미지 크기입니다. 클수록 작거나 먼 인물을 찾지만 느려집니다. 기본값 640.|Tamaño de imagen para detectar personas. Más grande encuentra personas pequeñas o lejanas, pero es más lento. Por defecto 640.
Confidence needed for a detection to be matched first. Default 0.5.|最初に照合される検出に必要な信頼度です。既定は 0.5。|优先参与匹配的检测所需的置信度。默认 0.5。|먼저 매칭되는 검출에 필요한 신뢰도입니다. 기본값 0.5.|Confianza necesaria para que una detección se asocie primero. Por defecto 0,5.
Weaker detections above this still keep existing people tracked. Default 0.1.|これを超える弱い検出でも、すでにいる人物の追跡を続けるのに使います。既定は 0.1。|高于此值的较弱检测仍可用于维持已有人物的跟踪。默认 0.1。|이 값을 넘는 약한 검출도 기존 인물의 추적을 이어 가는 데 씁니다. 기본값 0.1.|Las detecciones débiles por encima de este valor mantienen el seguimiento de personas ya existentes. Por defecto 0,1.
Confidence needed to start a new person. Raise it if extra people appear. Default 0.6.|新しい人物として追加するのに必要な信頼度です。余分な人物が出るときは大きくしてください。既定は 0.6。|新增人物所需的置信度。出现多余人物时请调高。默认 0.6。|새 인물로 추가하는 데 필요한 신뢰도입니다. 불필요한 인물이 생기면 높이세요. 기본값 0.6.|Confianza necesaria para crear una persona nueva. Súbelo si aparecen personas de más. Por defecto 0,6.
How long a hidden person is remembered before getting a new number. Default 30.|隠れた人物を、新しい番号にせず覚えておくフレーム数です。既定は 30。|人物被遮挡后，在分配新编号前保留记忆的帧数。默认 30。|가려진 인물을 새 번호를 주지 않고 기억해 두는 프레임 수입니다. 기본값 30.|Cuántos fotogramas se recuerda a una persona oculta antes de darle un número nuevo. Por defecto 30.
How loosely boxes are matched between frames. Higher keeps fast-moving people. Default 0.8.|フレーム間で枠を対応づける緩さです。大きいほど速く動く人物を見失いにくくなります。既定は 0.8。|跨帧匹配框的宽松程度。越高越不易丢失快速移动的人物。默认 0.8。|프레임 사이에서 상자를 대응시키는 느슨함입니다. 높을수록 빠르게 움직이는 인물을 놓치지 않습니다. 기본값 0.8.|Holgura al asociar cajas entre fotogramas. Un valor alto no pierde a personas que se mueven rápido. Por defecto 0,8.
Downloading the face images {percent}%|顔画像をダウンロード中 {percent}%|正在下载人脸图像 {percent}%|얼굴 이미지 다운로드 중 {percent}%|Descargando las imágenes de caras {percent}%
The face images could not be downloaded ({error}). Restart CAMO to try again.|顔画像をダウンロードできませんでした（{error}）。CAMO を再起動すると、もう一度試します。|无法下载人脸图像（{error}）。重新启动 CAMO 即可重试。|얼굴 이미지를 내려받지 못했습니다({error}). CAMO를 다시 시작하면 다시 시도합니다.|No se pudieron descargar las imágenes de caras ({error}). Reinicia CAMO para volver a intentarlo.
People|人物|人物|인물|Personas
Analysis|解析|分析|분석|Análisis
Start (s)|開始（秒）|开始（秒）|시작(초)|Inicio (s)
End (s)|終了（秒）|结束（秒）|끝(초)|Fin (s)
End of video|最後まで|到结尾|끝까지|Hasta el final
Here|現在位置|当前位置|현재 위치|Aquí
Use the preview's current position|プレビューの再生位置を使う|使用预览的当前位置|미리보기의 현재 위치 사용|Usar la posición actual de la vista previa
Frames per second to analyze, and to detect faces in. Fewer is faster. Default 10.|人物と顔を検出する1秒あたりのフレーム数です。少ないほど速くなります。既定は 10。|每秒用于检测人物和人脸的帧数。越少越快。默认 10。|1초에 인물과 얼굴을 검출할 프레임 수입니다. 적을수록 빠릅니다. 기본값 10.|Fotogramas por segundo en los que se detectan personas y caras. Menos es más rápido. Por defecto 10.
Frames per second of the anonymized video. Above the analysis FPS, positions in between are interpolated. Default 10.|匿名化した動画の1秒あたりのフレーム数です。解析の FPS より大きいときは、間のフレームの位置を補間します。既定は 10。|匿名化视频的每秒帧数。高于分析 FPS 时，中间帧的位置会被插值。默认 10。|익명화한 동영상의 초당 프레임 수입니다. 분석 FPS보다 크면 사이 프레임의 위치를 보간합니다. 기본값 10.|Fotogramas por segundo del vídeo anonimizado. Por encima de los FPS del análisis, las posiciones intermedias se interpolan. Por defecto 10.
Include audio|音声を含める|包含音频|음성 포함|Incluir audio
The end must be after the start.|終了は開始より後にしてください。|结束必须晚于开始。|끝은 시작보다 뒤여야 합니다.|El fin debe ser posterior al inicio.
Range|範囲|范围|범위|Rango
{start}–{end} s|{start}〜{end} 秒|{start}–{end} 秒|{start}–{end}초|{start}–{end} s
Analysis FPS|解析の FPS|分析 FPS|분석 FPS|FPS del análisis
Analyzed frames|解析したフレーム|分析的帧|분석한 프레임|Fotogramas analizados
No limit|制限なし|不限制|제한 없음|Sin límite
How far a face may turn left or right and still be swapped. Empty means no limit (default).|顔が左右に何度まで向いていても入れ替えるか。空欄なら制限なし（既定）。|人脸左右转动多少度以内仍进行替换。留空表示不限制（默认）。|얼굴이 좌우로 몇 도까지 돌아가도 교체할지. 비워 두면 제한 없음(기본값).|Cuánto puede girar la cara a izquierda o derecha y seguir cambiándose. Vacío: sin límite (por defecto).
How far a face may look up or down and still be swapped. Empty means no limit (default).|顔が上下に何度まで向いていても入れ替えるか。空欄なら制限なし（既定）。|人脸上下转动多少度以内仍进行替换。留空表示不限制（默认）。|얼굴이 위아래로 몇 도까지 향해도 교체할지. 비워 두면 제한 없음(기본값).|Cuánto puede mirar la cara arriba o abajo y seguir cambiándose. Vacío: sin límite (por defecto).
Image size for face detection, used by Analyze people. Raise it when faces are small in the frame.|顔検出に使う画像サイズです。「人物を解析」で使われます。画面内の顔が小さいときは大きくしてください。|人脸检测使用的图像尺寸，在“分析人物”时使用。画面中人脸较小时请调大。|얼굴 검출에 쓰는 이미지 크기로, ‘인물 분석’에 사용됩니다. 화면 속 얼굴이 작을 때는 키우세요.|Tamaño de imagen para detectar caras, usado en Analizar personas. Súbelo si las caras salen pequeñas.
Line drawing|線画にする|转为线稿|선화로 만들기|Dibujo de líneas
After each person's anonymization, turn every frame into black lines on white.|人物ごとの匿名化のあとで、フレームを白地に黒い線の線画にします。|在逐人匿名化之后，把每一帧变成白底黑线的线稿。|인물별 익명화 뒤에 프레임을 흰 바탕에 검은 선의 선화로 만듭니다.|Tras anonimizar a cada persona, convierte cada fotograma en líneas negras sobre blanco.
Style|種類|类型|종류|Estilo
Canny draws the edges of the whole frame and is fast. TEED and Informative Drawings are learned models that keep gaze and expression; they draw only around the people (the rest is white), download their model on first use, and are slow without a GPU.|Canny は画面全体の輪郭を描き、速く処理できます。TEED と Informative Drawings は学習済みのモデルで、視線や表情が残ります。人物の周りだけを線画にし（ほかは白）、初回にモデルをダウンロードします。GPU がないと時間がかかります。|Canny 描绘整个画面的边缘，速度快。TEED 和 Informative Drawings 是训练好的模型，能保留视线和表情；只在人物周围绘制线条（其余为白色），首次使用时下载模型，没有 GPU 时较慢。|Canny는 화면 전체의 윤곽을 그리며 빠릅니다. TEED와 Informative Drawings는 학습된 모델로 시선과 표정이 남습니다. 인물 주변만 선화로 만들고(나머지는 흰색), 처음 쓸 때 모델을 내려받으며, GPU가 없으면 오래 걸립니다.|Canny dibuja los bordes de todo el fotograma y es rápido. TEED e Informative Drawings son modelos entrenados que conservan la mirada y la expresión; solo dibujan alrededor de las personas (el resto queda en blanco), descargan su modelo la primera vez y son lentos sin GPU.
Loading the line drawing model|線画のモデルを読み込み中|正在加载线稿模型|선화 모델을 불러오는 중|Cargando el modelo de dibujo de líneas
Downloading the line drawing model {percent}%|線画のモデルをダウンロード中 {percent}%|正在下载线稿模型 {percent}%|선화 모델 다운로드 중 {percent}%|Descargando el modelo de dibujo de líneas {percent} %
The line drawing runs on the CPU, which can take a long time.|線画は CPU で処理するため、時間がかかることがあります。|线稿在 CPU 上处理，可能需要较长时间。|선화를 CPU에서 처리하므로 오래 걸릴 수 있습니다.|El dibujo de líneas se procesa en la CPU y puede tardar mucho.
The downloaded line drawing model is damaged. Try again.|ダウンロードした線画のモデルが壊れています。もう一度試してください。|下载的线稿模型已损坏，请重试。|내려받은 선화 모델이 손상되었습니다. 다시 시도하세요.|El modelo de dibujo de líneas descargado está dañado. Inténtalo de nuevo.
Saved. The voice was shifted by {semitones} semitones.|保存しました。声の高さを {semitones} 半音変えました。|已保存。声音的音高改变了 {semitones} 个半音。|저장했습니다. 목소리 높이를 {semitones}반음 바꿨습니다.|Guardado. La voz se ha desplazado {semitones} semitonos.
Pitch shift must be between -12 and 12.|声の高さの変更は -12〜12 にしてください。|音高变化必须在 -12 到 12 之间。|목소리 높이 변경은 -12~12 사이여야 합니다.|El cambio de tono debe estar entre -12 y 12.
{semitones} semitones|{semitones} 半音|{semitones} 个半音|{semitones}반음|{semitones} semitonos
Voice pitch|声の高さ|声音音高|목소리 높이|Tono de voz
Unchanged|変えない|不变|그대로|Sin cambio
Drag right to raise the voice and left to lower it, by up to 12 semitones, to make it harder to recognize. In the middle (0) the voice is left unchanged.|右に動かすと声が高く、左に動かすと低くなり、誰の声か分かりにくくなります（最大 12 半音）。真ん中（0）では声を変えません。|向右拖动升高声音，向左拖动降低声音，使声音更难被认出（最多 12 个半音）。在中间（0）时不改变声音。|오른쪽으로 끌면 목소리가 높아지고 왼쪽으로 끌면 낮아져 누구 목소리인지 알아보기 어려워집니다(최대 12반음). 가운데(0)에서는 목소리를 바꾸지 않습니다.|Arrastra a la derecha para subir la voz y a la izquierda para bajarla, hasta 12 semitonos, para que sea más difícil de reconocer. En el centro (0) la voz no cambia.
Choose how far to shift the voice.|声の高さをどれだけ変えるか選んでください。|请选择声音音高的改变幅度。|목소리 높이를 얼마나 바꿀지 고르세요.|Elige cuánto cambiar el tono de la voz.
Background too|背景も描く|也绘制背景|배경도 그리기|También el fondo
TEED and Informative Drawings draw only around the people unless this is on; with it on, they draw the whole frame, so the surroundings stay visible. It takes longer. Canny always draws the whole frame.|オフのとき、TEED と Informative Drawings は人物の周りだけを描きます。オンにすると画面全体を描くので、周りの様子も残ります。時間は長くかかります。Canny は常に画面全体を描きます。|关闭时，TEED 和 Informative Drawings 只绘制人物周围；打开后绘制整个画面，周围环境也会保留，但耗时更长。Canny 总是绘制整个画面。|끄면 TEED와 Informative Drawings는 인물 주변만 그립니다. 켜면 화면 전체를 그리므로 주변 모습도 남지만 시간이 더 걸립니다. Canny는 항상 화면 전체를 그립니다.|Si está desactivado, TEED e Informative Drawings solo dibujan alrededor de las personas; activado, dibujan todo el fotograma y el entorno sigue visible, pero tarda más. Canny siempre dibuja todo el fotograma.
`.trim().split('\n');

const dictionary = new Map(messages.map(line => {
  const [source, ...translations] = line.split('|');
  return [source, translations];
}));
const languages = ['ja', 'zh', 'ko', 'es'];
let language = localStorage.getItem('camo-language') || (navigator.language || 'en').slice(0, 2);
if (!languages.includes(language)) language = 'en';
const sources = new WeakMap();
const text = node => node.nodeValue?.trim();

export const getLanguage = () => language;

export function tr(source, parameters = {}) {
  const translated = dictionary.get(source)?.[languages.indexOf(language)] || source;
  return translated.replace(/\{(\w+)\}/g, (token, name) => parameters?.[name] ?? token);
}

export function localize(root) {
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  let node;
  while ((node = walker.nextNode())) {
    const current = text(node);
    const source = sources.get(node) || current;
    if (!dictionary.has(source)) continue;
    sources.set(node, source);
    node.nodeValue = node.nodeValue.replace(current, tr(source));
  }
  for (const element of root.querySelectorAll('[aria-label],[placeholder],[title]')) {
    const stored = sources.get(element) || {};
    for (const attribute of ['aria-label', 'placeholder', 'title']) {
      const source = stored[attribute] || element.getAttribute(attribute);
      if (!dictionary.has(source)) continue;
      stored[attribute] = source;
      element.setAttribute(attribute, tr(source));
    }
    sources.set(element, stored);
  }
}

export function setLanguage(value) {
  language = languages.includes(value) ? value : 'en';
  document.documentElement.lang = language === 'zh' ? 'zh-Hans' : language;
  localStorage.setItem('camo-language', language);
  localize(document.body);
}
