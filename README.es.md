# CAMO

**C**onversation **A**nonymization and **M**asking **O**perator

<p align="center">
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/icon.png" width="220" alt="CAMO">
</p>

## Idiomas

- [English](https://github.com/Taiga-Mori/CAMO/blob/main/README.md)
- [日本語](https://github.com/Taiga-Mori/CAMO/blob/main/README.ja.md)
- [简体中文](https://github.com/Taiga-Mori/CAMO/blob/main/README.zh.md)
- [한국어](https://github.com/Taiga-Mori/CAMO/blob/main/README.ko.md)
- [Español](https://github.com/Taiga-Mori/CAMO/blob/main/README.es.md)

## Descripción

CAMO es una herramienta local que se usa en el navegador para anonimizar a las personas que aparecen en vídeos de conversaciones y en imágenes fijas. Sigue a cada persona y, para cada una, puedes elegir cambiar su cara por una generada, pixelarla, taparla en negro o dejarla como está. También puede convertir los fotogramas en un dibujo de líneas, con uno de tres estilos. Todo se ejecuta en tu propio ordenador, con una GPU de NVIDIA, Apple silicon o la CPU. La interfaz está disponible en inglés, japonés, chino simplificado, coreano y español.

## Uso previsto

**CAMO está pensado solo para la investigación: anonimizar grabaciones, como datos de conversaciones, para presentarlas en congresos, publicarlas en artículos o compartirlas con otros investigadores.** No uses CAMO, sus resultados ni sus caras de referencia para cometer delitos ni para dañar a nadie; por ejemplo, para engañar a otras personas, suplantar a alguien, cometer fraudes, acosar, crear contenido falso o engañoso sobre personas reales u ocultar la identidad de alguien ante una investigación.

## Interfaz

![Interfaz](https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/docs/media/camo-interface-es.png)

CAMO en el navegador después de anonimizar el vídeo de ejemplo: arriba a la izquierda el vídeo o la imagen, arriba a la derecha los ajustes de anonimización y el resultado, y abajo el análisis con una tarjeta por persona. Arrastra los bordes entre las zonas para cambiar su tamaño; haz doble clic en un borde para restablecerlo.

## Ejemplos

<p align="center">
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_original.gif" alt="Original" width="24%" />
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_face_swap.gif" alt="Cambio de cara" width="24%" />
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_mosaic.gif" alt="Mosaico" width="24%" />
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_blackout.gif" alt="Tapado en negro" width="24%" />
  <br>
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_line_canny.gif" alt="Dibujo de líneas: Canny" width="32%" />
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_line_teed.gif" alt="Dibujo de líneas: TEED" width="32%" />
  <img src="https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/asset/sample_line_informative.gif" alt="Dibujo de líneas: Informative Drawings" width="32%" />
</p>

Arriba: original, cambio de cara, mosaico y tapado en negro. Abajo: los tres estilos de dibujo de líneas (Canny, TEED, Informative Drawings), sin anonimizar a cada persona. La entrada es [`sample/interview.mp4`](https://github.com/Taiga-Mori/CAMO/blob/main/sample/interview.mp4), un vídeo generado con IA de una persona que no existe. El cambio de cara usa la cara de referencia `ea_f40_round.jpg`.

## Inicio rápido

Instala Python 3.10 o posterior y, después, instala e inicia CAMO:

```bash
python -m pip install camoface
camo
```

Para instalar el código más reciente de GitHub, usa `python -m pip install "git+https://github.com/Taiga-Mori/CAMO.git"`.

`camo` inicia el servidor local y abre [http://127.0.0.1:8766](http://127.0.0.1:8766) en el navegador (`--no-browser` para no abrirlo, `--port` para cambiar el puerto). Si CAMO se ejecuta en otra máquina, usa el reenvío de puertos de SSH. La interfaz puede leer archivos locales, así que permite el acceso solo a usuarios de confianza.

Se usa el FFmpeg del PATH si está instalado; si no, la copia incluida en `imageio-ffmpeg`. Los modelos y las caras de referencia se descargan la primera vez que se necesitan. Los modelos, los archivos subidos y sus resultados, las cachés y tus propias imágenes de caras se guardan en una carpeta de datos por usuario (macOS: `~/Library/Application Support/CAMO`, Windows: `%LOCALAPPDATA%\CAMO`, Linux: `~/.local/share/camo`); cámbiala con `--data-dir` o `CAMO_HOME`. Añade más carpetas de caras con `--faces DIR` (se puede repetir) o `CAMO_FACES`, y tus propios pesos de pose con `--model`.

En Google Colab (Python 3.12, GPU NVIDIA), instala en su lugar las dependencias con versiones fijadas para Colab desde una copia del código fuente, reinicia la sesión y abre CAMO con `python app.py`:

```bash
pip install -r requirements-colab.txt
```

### Aplicación de escritorio

En cada [versión de GitHub](https://github.com/Taiga-Mori/CAMO/releases) se adjuntan aplicaciones listas para macOS (Apple silicon) y Windows. En macOS, descarga `CAMO-macos-arm64.zip`, descomprímelo y abre CAMO. Para Windows hay dos versiones:

- `CAMO-windows-x64-cpu.zip` funciona en cualquier PC, con la CPU.
- `CAMO-windows-x64-gpu.7z` usa una GPU NVIDIA mediante CUDA. Solo necesita un controlador NVIDIA compatible con CUDA 13 (versión 580 o posterior). Cuando no cabe en un solo archivo se divide en partes (`.7z.001`, `.7z.002`, …): descarga todas las partes en la misma carpeta y extrae `.7z.001` con [7-Zip](https://www.7-zip.org/), que las une.

Conserva entera la carpeta `CAMO` descomprimida: `CAMO.exe` necesita la carpeta `_internal` que está a su lado, con Python y todas las bibliotecas. Puedes mover la carpeta completa a donde quieras; para abrir CAMO desde el escritorio o el menú Inicio, crea un acceso directo a `CAMO.exe` (clic derecho → Mostrar más opciones → Crear acceso directo) en lugar de mover solo el exe.

**Aviso en el primer inicio.** Las aplicaciones no están firmadas con un certificado de desarrollador de Apple o Microsoft, así que el sistema muestra un aviso la primera vez que abres una copia descargada:

- **macOS** indica que Apple no puede verificar CAMO. Cierra el mensaje, abre **Ajustes del Sistema → Privacidad y seguridad**, desplázate hasta la nota sobre CAMO y pulsa **Abrir igualmente**.
- **Windows** muestra «Windows protegió su PC». Pulsa **Más información → Ejecutar de todas formas**. Windows 11 con el Control inteligente de aplicaciones activado bloquea las aplicaciones sin firmar sin ofrecer ejecutarlas.

`python -m pip install "camoface[desktop]"` añade `camo-app`, que abre CAMO en su propia ventana en lugar del navegador; al cerrar la ventana se detiene CAMO.

Para crear una aplicación independiente que incluya Python y todas las dependencias, ejecuta `python -m pip install ".[desktop]" pyinstaller` y `pyinstaller packaging/CAMO.spec` desde una copia del código fuente en el sistema de destino: en macOS se obtiene `dist/CAMO.app` y en Windows `dist/CAMO/CAMO.exe`.

## Flujo de trabajo

### 1. Abre un vídeo o una imagen

![Abre un vídeo o una imagen](https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/docs/media/camo-step1-es.png)

Pulsa **Abrir archivo** o suelta un archivo en la página; un archivo subido se guarda en la carpeta de datos y el resultado se puede descargar. También puedes escribir una ruta de la máquina donde se ejecuta CAMO: el archivo se abre donde está y el resultado se guarda a su lado como `name_anonymized.mp4`.

### 2. Analiza a las personas

![Analiza a las personas](https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/docs/media/camo-step2-es.png)

Elige el intervalo de tiempo (**Aquí** rellena la posición de reproducción; deja el final vacío para analizar hasta el final) y los FPS del análisis (10 fps por defecto), y pulsa **Analizar personas**. El seguimiento de pose de YOLO26 sigue a cada persona y las caras se detectan en los mismos fotogramas. Los huecos entre detecciones de la misma persona se rellenan, y los fotogramas en los que no se detecta a nadie se tapan por completo en negro. Cada persona recibe una tarjeta.

### 3. Elige cómo anonimizar a cada persona

![Elige cómo anonimizar a cada persona](https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/docs/media/camo-step3-es.png)

En cada tarjeta, elige **Cambio de cara**, **Mosaico**, **Tapar en negro** o **No procesar**; **Todos** ajusta a todas las personas a la vez. Para el cambio de cara, pulsa el botón de la cara para elegir la que se pondrá: el selector filtra las caras generadas por ascendencia, género, edad y forma de la cara, y **Añadir imagen de cara** añade las tuyas. Para el mosaico, un control deslizante ajusta lo grueso que es. El mosaico y el tapado en negro cubren la cara que encuentra el detector de caras, ampliada para incluir el pelo y la barbilla; donde no se encuentra ninguna cara, cubren la cabeza estimada a partir de los puntos clave de la pose.

### 4. Anonimiza

![Anonimiza](https://raw.githubusercontent.com/Taiga-Mori/CAMO/main/docs/media/camo-step4-es.png)

Elige los FPS de salida (10 fps por defecto, o los del original si son menos), si se conserva el audio y si se anonimiza la voz (cambio de tono), y, si quieres, convierte los fotogramas en un dibujo de líneas (líneas negras sobre blanco). **Estilo**: **Canny** dibuja los bordes de todo el fotograma y es rápido; **TEED** (contornos limpios) e **Informative Drawings** (tipo boceto, más detalle) son modelos entrenados que conservan la mirada y la expresión, solo dibujan alrededor de las personas (el resto queda en blanco, salvo con **También el fondo**) y descargan su modelo la primera vez. Pulsa **Anonimizar**: CAMO escribe un MP4 H.264 del intervalo analizado, o la imagen anonimizada. Los fotogramas entre fotogramas analizados se interpolan, y en la salida solo se usan fotogramas anonimizados. Previsualiza el resultado y descárgalo; para cambiarlo, ajusta los ajustes y vuelve a anonimizar, y el análisis se reutiliza.

El cambio de cara es prudente: una cara que debe cambiarse se tapa en negro en cualquier fotograma en el que no se encuentre. Los límites opcionales de giro horizontal y vertical (sin límite por defecto) también tapan las caras demasiado giradas.

## Modelos y velocidad

| Etapa | Modelo | Notas |
|---|---|---|
| Seguimiento de personas | YOLO26 pose (n, s, m, l, x) con ByteTrack o BoT-SORT | Nano por defecto |
| Detección de caras | SCRFD-10G con cinco puntos clave | una vez por fotograma analizado sobre todo el fotograma; las caras se asignan a las personas por los puntos clave de la cabeza |
| Identidad | ArcFace w600k_r50 | una vez por imagen de cara |
| Cambio de cara | HyperSwap 1a/1b/1c 256 (1a por defecto), InSwapper 128 | |
| Dibujo de líneas | Canny (OpenCV), TEED, Informative Drawings | TEED e Informative Drawings se ejecutan con PyTorch, solo dentro de los recuadros de las personas |

La orientación de la cabeza para los límites de ángulo opcionales se calcula a partir de los cinco puntos clave del detector, así que no se ejecuta ningún modelo de landmarks por fotograma. En GPU de NVIDIA, los modelos de caras se ejecutan con el proveedor CUDA de ONNX Runtime (unos 6 ms para la detección y 8 ms por cara cambiada en una RTX A6000; unos 1,5 GB de memoria de GPU en total). En Apple silicon se ejecutan con Core ML y el seguimiento se ejecuta en la GPU (MPS). Sin GPU, el cambio de cara tarda alrededor de un segundo por fotograma (medido con dos personas a 1152×648). Los modelos de dibujo de líneas tardan unos 10 ms (TEED) y 33 ms (Informative Drawings) por fotograma en una RTX 3090 con una persona a 1366×768, y unos 0,3 s y 1,7 s en una CPU de 16 núcleos; Canny tarda unos 3 ms en la CPU.

## Imágenes de caras

CAMO ofrece 864 caras de referencia ficticias para el cambio de cara, generadas con Qwen-Image-2.1 a partir de una única plantilla de prompt (ficticias, no identificables, de frente, estilo foto de pasaporte). Se descargan en el primer inicio (unos 37 MB, JPEG de 512 px) en la carpeta de datos, con nombres `{ascendencia}_{género}{edad}_{forma}.jpg` (por ejemplo `ea_f05_oval.jpg`):

- ascendencia: `ea` Asia oriental, `sea` Sudeste Asiático, `sa` Asia meridional, `mena` Oriente Medio o Norte de África, `ssa` África subsahariana, `eu` Europa, `latam` Latinoamérica (ascendencia mixta indígena americana y europea), `pi` islas del Pacífico o pueblos indígenas de Oceanía
- género: `m`, `f`; edad: `05`, `10`, `15`, `20`, `30`, `40`, `50`, `60`, `70`
- forma de la cara: `oval`, `round`, `square`, `oblong`, `heart`, `diamond`

También se ofrece cualquier otra imagen de una carpeta de caras.

Las mismas caras, junto con los originales de 1024 px, se publican como el conjunto de datos de Hugging Face [diverse-synthetic-faces](https://huggingface.co/datasets/Taiga-Mori/diverse-synthetic-faces).

## Licencias

El código de CAMO se distribuye bajo la GNU Affero General Public License v3.0 o posterior ([LICENSE](https://github.com/Taiga-Mori/CAMO/blob/main/LICENSE)) y se basa en Ultralytics, que es AGPL-3.0. CAMO no incluye pesos de modelos: cada modelo se descarga de su editor la primera vez que se usa, bajo la licencia de ese editor. **Los modelos de InsightFace y FaceFusion son solo para investigación no comercial, y el análisis ejecuta el detector de caras SCRFD en cada fotograma analizado, así que CAMO en su conjunto es para investigación no comercial.**

| Modelo | Uso | Licencia |
|---|---|---|
| Ultralytics YOLO26 pose | seguimiento de personas | AGPL-3.0 (Ultralytics Enterprise License para uso comercial) |
| InsightFace SCRFD-10G | detección de caras | solo investigación no comercial |
| InsightFace ArcFace w600k_r50 | identidad (cambio de cara) | solo investigación no comercial |
| FaceFusion HyperSwap 1a/1b/1c | cambio de cara | ResearchRAIL |
| InsightFace InSwapper 128 | cambio de cara | solo investigación no comercial |
| TEED | dibujo de líneas | MIT |
| Informative Drawings | dibujo de líneas | MIT |
| Qwen-Image-2.1 | generación de las caras de referencia | Qwen Research License (investigación y evaluación no comerciales) |

Las caras de referencia se generaron con Qwen-Image-2.1 y se ofrecen solo para investigación. Comprueba que tu uso está cubierto por estas licencias.

## Exención de responsabilidad

CAMO, las caras de referencia y el vídeo de ejemplo se ofrecen «tal cual», sin garantía de ningún tipo. Los autores no aceptan ninguna responsabilidad por el uso de CAMO o de sus resultados, ni por las consecuencias de ese uso. Nunca uses CAMO para cometer delitos ni para dañar a nadie. La anonimización automática puede pasar por alto personas o caras, así que revisa cada resultado antes de compartirlo. Eres el único responsable de que tu uso cumpla las leyes, normas y licencias aplicables, el consentimiento de las personas grabadas y la ética de la investigación.

## Desarrollo

Instala la copia del código en modo editable y ejecuta CAMO desde ella:

```bash
python -m pip install -e .
python app.py
```

`python app.py` guarda sus datos en `.work/` y no abre el navegador. Las capturas de este README se crean con `scripts/readme_screenshots.py`, y los GIF de ejemplo con `scripts/readme_gifs.py`. Al subir una etiqueta de versión como `v0.1.0` se crean los paquetes, se publican en PyPI y se adjuntan las aplicaciones de escritorio a una versión de GitHub (`.github/workflows/release.yml`).

## Agradecimientos

CAMO se basa en los siguientes proyectos y modelos. Agradecemos a sus autores.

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
