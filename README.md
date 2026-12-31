# Video Studio

Aplicación local para montar vídeos con pistas de imagen y audio, guiones y narraciones. Los materiales de trabajo se guardan en una carpeta temporal durante la sesión. Guarda el montaje como un ZIP autocontenido para seguir editándolo más adelante.

Video Studio sirve también como proyecto de prueba del framework SDLC. Desarrollador: José Ángel Sosa. [Repositorio](https://github.com/joseangelsosa/framework-sdlc-video-studio) · [Licencia MIT](LICENSE) del código propio. Los recursos y dependencias de terceros conservan sus licencias respectivas.

## Instalación en macOS y Windows

Necesitas Python de 64 bits 3.11 o 3.12, conexión a Internet durante la instalación y espacio para PyTorch, Kokoro y sus voces. La instalación de voz está dirigida a Mac con Apple Silicon y Windows x64. En Mac Intel y Windows ARM puedes instalar la aplicación sin Kokoro con `--without-voice` e importar narraciones. El instalador comprueba las herramientas y la síntesis antes de indicar que está listo.

Descarga el ZIP del [repositorio](https://github.com/joseangelsosa/framework-sdlc-video-studio) y descomprímelo, o clónalo con Git. Abre una terminal en la carpeta que contiene `pyproject.toml`.

### macOS

Instala [Homebrew](https://brew.sh/) si no está disponible. Sigue sus instrucciones para añadir `brew` al PATH. Después:

```sh
brew install python@3.11
python3.11 tools/install.py --system
```

El instalador usa Homebrew para instalar FFmpeg si falta. También puedes abrir `instalar.command` desde Finder. Para iniciar, abre `iniciar.command` o ejecuta:

```sh
.venv/bin/python -m video_studio.ui
```

Si macOS bloquea la apertura de los archivos `.command`, utiliza los comandos de Terminal.

### Windows

Instala [App Installer](https://learn.microsoft.com/windows/package-manager/winget/) si no tienes `winget`. En PowerShell:

```powershell
winget install --id Python.Python.3.11 --exact
```

Cierra y abre la terminal para que reconozca Python. Desde la carpeta del proyecto:

```powershell
py -3.11 tools/install.py --system
.\.venv\Scripts\python.exe -m video_studio.ui
```

También puedes ejecutar `instalar.cmd` y después `iniciar.cmd`. El instalador usa winget para instalar FFmpeg si falta. Si usas Python 3.12, ejecuta `py -3.12 tools/install.py --system` directamente.

### Qué prepara y cómo recuperar una instalación

El instalador crea `.venv`, instala el proyecto en modo editable y sus dependencias de voz, prepara el modelo de pronunciación de inglés y descarga [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) y sus voces. eSpeak NG llega mediante `espeakng-loader` en el entorno Python. Se comprueban FFmpeg, FFprobe, los codificadores H.264 y AAC y las seis voces en modo sin conexión. La caché se guarda en `~/Library/Caches/Video Studio` en macOS o en `%LOCALAPPDATA%\Video Studio` en Windows. Después de preparar los recursos, la síntesis es local.

- Si falla una descarga, comprueba la conexión, el espacio y los permisos y repite el comando de instalación. Se reutilizan las descargas disponibles.
- Si faltan FFmpeg o FFprobe, instala FFmpeg con `brew install ffmpeg` en Mac o `winget install --id Gyan.FFmpeg --exact` en Windows. Abre otra terminal y comprueba `ffmpeg -version` y `ffprobe -version`. También puedes indicar sus rutas en Configuración.
- Si pip indica que no hay una distribución compatible, comprueba que usas Python de 64 bits 3.11 o 3.12 y la arquitectura indicada. Para instalar solo el editor, añade `--without-voice` al comando de instalación. Podrás importar audio por bloque. Para habilitar la voz después, ejecuta el instalador normal en un equipo compatible.
- Para volver a comprobar la voz sin descargar, ejecuta `.venv/bin/python -m video_studio.voice_setup --verify` en Mac o `.\.venv\Scripts\python.exe -m video_studio.voice_setup --verify` en Windows. Si faltan recursos, repite el instalador con conexión.
- En Configuración, el intérprete de Kokoro `auto` usa el Python de la aplicación. Una ruta personalizada sigue utilizando su propio entorno y caché. Si vienes de una instalación antigua, cambia la ruta de `tts-evaluation` a `auto` después de instalar.

### Desde Git y actualizaciones

```sh
git clone https://github.com/joseangelsosa/framework-sdlc-video-studio.git
cd framework-sdlc-video-studio
```

Si el repositorio es privado, necesitas acceso de GitHub. Ejecuta el instalador de tu sistema desde esa carpeta. Para actualizar una copia Git, guarda tus cambios, ejecuta `git pull` y repite la instalación. Tus preferencias personales se conservan. Si usaste un ZIP, descomprime la versión nueva en otra carpeta e instala allí.

Para instalar sin que el script invoque el gestor del sistema, prepara FFmpeg en el PATH y ejecuta `python3.11 tools/install.py` en Mac o `py -3.11 tools/install.py` en Windows. Las dependencias se declaran en `pyproject.toml`.

## Inicio

El comando habitual abre directamente la interfaz versionada de la rama en el navegador.

```sh
.venv/bin/python -m video_studio.ui
```

En Windows usa `./.venv/Scripts/python.exe -m video_studio.ui`.
La dirección local aparece en la terminal. **Nuevo** reúne las opciones de
creación. **Abrir** abre directamente el diálogo para seleccionar un proyecto.
Las acciones del proyecto están disponibles mediante los iconos de la cabecera.

`VIDEO_STUDIO_NO_BROWSER=1` evita abrir el navegador automáticamente.
`VIDEO_STUDIO_PORT` permite elegir otro puerto.

El icono de ayuda junto al tema visual abre un índice buscable de las funciones. Está disponible incluso sin proyecto.

## Flujo

1. Pulsa «Crear vídeo desde imágenes y guion». Selecciona el paquete con `AIDT_Video.json` y sus imágenes. El modal permite copiar el prompt y el contrato.
2. El montaje ocupa la pantalla. Las narraciones pendientes se generan al importar el ZIP inicial con la voz del proyecto. Guardar un cambio de voz general regenera todas las narraciones de Kokoro y pendientes, conservando las voces específicas y los audios importados existentes. Al reabrir un proyecto guardado se restaura su estado. Puedes elegir idioma, voz y velocidad en «Voz del proyecto». El valor inicial detecta español o inglés.
3. Haz doble clic en un bloque para editar su guion y regenerar su audio. Usa Shift y clic para añadir clips a la selección. Mantén Shift y el botón del ratón y arrastra desde un hueco para dibujar un rectángulo. Arrastra un clip seleccionado o usa las flechas izquierda y derecha para mover toda la selección. Haz clic en un hueco para deseleccionar. Arrastra los bordes de un clip para recortarlo.
4. La línea bajo el cursor indica el tiempo. Al hacer clic se fija una marca de inicio que se guarda con el proyecto. Usa el zoom y el desplazamiento horizontal para recorrer el montaje.
5. El visor superior muestra el fotograma del cursor. Pulsa Espacio para reproducir o pausar todo el montaje, incluso fuera de las marcas de exportación.
6. Pulsa «Exportar» arriba a la derecha y elige la resolución. Las vistas previas son temporales y los vídeos finales se guardan en `workspace/exports/`.

El símbolo de cadena en cada imagen enlaza su movimiento con la voz del bloque. Púlsalo para romper o recuperar el enlace. «Añadir música» muestra enlaces a recomendaciones de Pixabay. Descarga el archivo desde el navegador y arrástralo al modal o selecciónalo desde el equipo. El editor lo copia al proyecto. Los proyectos nuevos incluyen la pista 642002 de la carpeta media. Los controles de voz y música empiezan en 100% y 20%. La música se repite si hace falta y termina dentro de la duración del montaje.

El símbolo situado en la frontera entre bloques permite unirlos o separarlos. Al unirlos se acercan hasta tocarse. Al mover o ampliar un bloque, los vecinos que encuentra se desplazan en cadena. El movimiento se limita al llegar al inicio del montaje.

El icono de disco guarda un único ZIP con el JSON de montaje y sus imágenes, narraciones y música. Por defecto se guarda en `~/Documents/Video Studio/` con el título del vídeo como nombre. La carpeta se crea al primer guardado. El icono de carpeta abre el ZIP guardado. La copia de trabajo se elimina al cambiar de proyecto o cerrar la sesión, con un aviso si hay cambios pendientes. El icono de engranaje de la cabecera abre los ajustes locales de herramientas.

Los tiempos se guardan a 30 fotogramas por segundo. El vídeo usa H.264 y AAC y conserva las proporciones de las imágenes. Los proyectos anteriores se abren con sus tiempos iniciales derivados del audio. La recuperación copia los recursos de proyectos anteriores al espacio temporal, conservando el proyecto original.

El ZIP inicial de contenido admite hasta 100 MiB, 250 MiB descomprimidos y 500 entradas. Cada imagen admite hasta 25 MiB. Si falta un archivo o el paquete no es válido, se informa del problema sin crear un proyecto.

## Contrato de contenido

El contrato versión 2 contiene bloques en orden de montaje. Cada bloque requiere `id`, `role`, `script` e `image`. Los identificadores son alfanuméricos y únicos. `image` es un nombre de archivo PNG, JPEG o WebP en la carpeta de origen. `image_prompt` describe la imagen y `duration_seconds` permite fijar su duración.

El prompt solicita una imagen independiente para la apertura y otra para el cierre. Sus roles son `opening` y `closing`, llevan `visual_only: true` y tienen el guion vacío. Duran dos segundos por defecto. Los bloques centrales usan `content`, con imagen y texto narrado. La duración inicial de contenido es de cinco segundos si se omite. Al generar voz se ajustan los tiempos iniciales si no se han editado manualmente.

El ZIP generado debe incluir las imágenes de ambos extremos. El contrato anterior ya no se importa.

```json
{
  "version": 2,
  "title": "Mi vídeo",
  "blocks": [
    {
      "id": "INICIO",
      "role": "opening",
      "visual_only": true,
      "script": "",
      "image": "INICIO.png",
      "image_prompt": "Cortinilla de apertura horizontal sin texto.",
      "duration_seconds": 2
    },
    {
      "id": "B001",
      "role": "content",
      "script": "Texto del primer corte.",
      "image": "B001.png",
      "image_prompt": "Paisaje horizontal sin texto.",
      "duration_seconds": 5
    },
    {
      "id": "FIN",
      "role": "closing",
      "visual_only": true,
      "script": "",
      "image": "FIN.png",
      "image_prompt": "Cortinilla de cierre horizontal sin texto.",
      "duration_seconds": 2
    }
  ]
}
```

Si modificas manualmente los tiempos, revisa que la narración completa quepa en su elemento. Un recorte puede cortar palabras.

## Kokoro

El instalador prepara Kokoro en el entorno de Video Studio. En Configuración, `auto` selecciona el Python de la aplicación. También puedes indicar un intérprete personalizado; en ese caso se usa la caché del entorno indicado. La síntesis no descarga modelos. La generación de bloques pendientes comienza al importar el ZIP inicial de contenido. Puedes regenerar un bloque desde su modal.

Las voces iniciales son Dora y Alex en español a velocidad 0.9, y las voces Heart, Michael, Emma y George en inglés a velocidad 1.0. La detección usa palabras frecuentes y elige español cuando el texto resulta ambiguo. Las preferencias manuales se guardan por bloque. Las voces españolas son preferencias provisionales y no garantizan acento peninsular. Los metadatos de síntesis se conservan en el proyecto. Si cambia un guion generado, hay que regenerar o importar otra narración antes de exportar.

## Subtítulos

La pista Subtítulos sigue los clips de Voz al moverlos o recortarlos. Las frases se estiman a partir del guion y de la duración del audio. Sus tiempos son aproximados y se pueden ajustar desde el botón de edición de la pista.

El editor permite cambiar el texto, el inicio y el fin de cada frase en segundos del audio original. Los intervalos deben quedar ordenados y sin solaparse. Al cambiar el guion se vuelven a estimar las frases. Al regenerar una voz, se estiman las frases automáticas con la nueva duración y se reajustan proporcionalmente los tiempos de las frases editadas, conservando su texto.

La pista empieza activada. Pulsa su icono de ojo para incluir o excluir los subtítulos en la vista previa y la exportación. La preferencia guardada se conserva al reabrir, y sin una preferencia previa la pista está activa. La pista de música dispone del mismo icono de activación, conserva sus tiempos y volumen y permite exportar sin música.

El botón de configuración de la pista abre el modal de edición. Los botones de reducir y ampliar ajustan la letra entre el 2% y el 8% de la altura del vídeo. Puedes elegir texto blanco o negro y ajustar la opacidad del fondo de color opuesto. La muestra conserva la proporción 16:9 y sitúa el texto sobre la imagen correspondiente al instante de la frase. Está disponible con la pista desactivada.

La capa de texto utiliza CoreText y CoreGraphics en macOS y Pillow en Windows. El vídeo exportado incluye los subtítulos en la imagen y se pueden desactivar antes de generar la salida.

## Estado de las operaciones

La franja inferior conserva el último mensaje hasta que se produce otra operación o aviso. Durante la exportación muestra la fase y el avance estimado a partir del tiempo de vídeo procesado. La generación de narraciones muestra el bloque y los segmentos terminados. Las esperas sin una medida disponible muestran una barra animada. Al finalizar o fallar una operación, la barra desaparece y el resultado permanece visible.

Durante la exportación, el botón **Cancelar** de la barra inferior detiene el procesamiento. Se descartan los archivos parciales y el montaje queda disponible para volver a generar.

Los vídeos se guardan en `workspace/exports/` con el título y la fecha y hora locales al iniciar la exportación, por ejemplo `Mi vídeo_23-12-2026_14-07.mp4`. Los caracteres incompatibles del título se sustituyen por guiones bajos. Si el nombre ya existe, se añade un contador como `_2`.

## Comprobaciones

```sh
python3 -m unittest discover -s tests
openspec validate --all --strict --no-interactive
```

Las pruebas aisladas cubren persistencia, contratos, validación, construcción de comandos y la comunicación con Kokoro. La ejecución real del montaje y la interfaz requieren los programas y dependencias indicados.

Las imágenes contiguas se disuelven durante un máximo de medio segundo. Los huecos se mantienen negros.

### Vista previa en vivo

Sitúa el cursor en Montaje para inspeccionar el fotograma. Los cuatro controles permiten ir al inicio, reproducir, pausar e ir al final. Espacio alterna reproducción y pausa. Las imágenes se preparan en segundo plano para la vista previa y siguen disponibles en su formato original si la caché falla. En ventanas pequeñas puedes desplazarte hasta las pistas. El visor incluye las disoluciones entre clips y las pistas activas. Las cortinillas de los extremos y el fundido final de música se aplican al exportar. Si un recurso falla, busca otra posición.

## Configuración de la aplicación

La cabecera permite alternar tema e idioma y abrir **Configuración**. La primera apertura usa tema oscuro y español. Las elecciones se guardan por usuario. Los ajustes para proyectos nuevos incluyen escala, resolución, voz, volúmenes, pistas, subtítulos y fundidos. Los proyectos existentes conservan sus propios ajustes.

En Configuración también se editan rutas de herramientas y carpetas, perfiles de preparación, prioridad visual y prompts. Los perfiles tienen su propio editor. Las instrucciones editables se combinan con los contratos que genera la aplicación.

Los archivos personales se guardan en `~/Library/Application Support/Video Studio` en macOS y en `$XDG_CONFIG_HOME/video-studio` (o `~/.config/video-studio`) en otros sistemas. Se puede elegir otra carpeta con `VIDEO_STUDIO_CONFIG_DIR`. Contiene `settings.json`, `prompts.json`, `prompt-profiles.json` y `languages/es.json` y `languages/en.json`. Los catálogos de idioma incluyen etiquetas y ayuda. Las etiquetas con `{0}`, `{1}` y similares conservan sus parámetros al traducirse.

Al iniciar, la aplicación copia únicamente los archivos ausentes desde `video_studio/defaults/`. Si existe el antiguo `.video-studio/prompt-profiles.json` y aún no hay catálogo personal, se importa ese archivo. Los archivos personales existentes se conservan al actualizar. Las claves nuevas ausentes usan los valores incluidos. Si un archivo es inválido, corrígelo en la ruta indicada; la aplicación avisa y conserva su contenido. Reinicia la aplicación para recargar cambios externos en preferencias o perfiles.

## Editor principal

Inicia Video Studio con el comando habitual.

```sh
.venv/bin/python -m video_studio.ui
```

También funciona el comando instalado `video-studio`. La terminal indica la
dirección local. Guarda el proyecto con el icono **Guardar proyecto** antes de
cerrar el servidor.
