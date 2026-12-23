# Diseño

## Contexto

El proyecto versión 1 guarda escenas consecutivas y deriva su duración del audio. La interfaz actual edita fichas y el render concatena escenas.

## Objetivos y límites

Separar el tiempo de imagen y audio, conservar el vínculo con el guion y reutilizar el montaje local. Quedan fuera las transiciones, mezclas de audio, efectos y edición de forma de onda.

## Decisiones

- Guardar tiempos en fotogramas a 30 fps en un proyecto versión 2. Cada bloque conserva su identificador y guion. Los elementos guardan referencia, inicio, fin y desplazamiento dentro del medio. Los bordes recortan y el cuerpo mueve. Los audios no se solapan y las imágenes tampoco. Los huecos se representan como negro y silencio. Se valida el rango del archivo al recortar audio.
- Migrar en memoria los proyectos versión 1 usando la duración de audio obtenida con FFprobe. Conservar referencias y guardar la versión nueva al editar. Si falta audio, usar una duración provisional identificada como pendiente.
- Implementar el editor en NiceGUI con eventos de puntero y escala temporal compartida. Validar los cambios también en Python. Guardar al terminar el gesto y mostrar el tiempo en segundos.
- El contrato externo versión 1 contiene `version`, `title` y `blocks` ordenados con `id`, `script`, `image` y `duration_seconds` opcional. La imagen es un nombre de archivo relativo a la carpeta de importación. El prompt visible incluye instrucciones y ejemplo JSON. Importar valida identificadores y rutas, copia los archivos disponibles y conserva los ausentes como pendientes. La duración inicial usa el audio generado cuando existe y la duración indicada o cinco segundos en otro caso.
- Reutilizar el adaptador Kokoro para una síntesis por bloque. La acción múltiple procesa cada bloque por separado y registra fallos individuales. Al generar por primera vez, ajustar el audio y la imagen asociados a la duración del WAV si conservan sus tiempos iniciales. Si ya hay edición temporal, conservarla y avisar cuando el audio no quepa completo.
- El render usa una instantánea del proyecto. Construye la pista visual con huecos negros y la pista de audio con silencios y recortes según tiempos. Reload genera un MP4 independiente de 480 píxeles de ancho y 30 fps con H.264 de ajuste rápido y AAC. La exportación final ofrece 720p (1280 × 720) por defecto, 1024 × 576, 854 × 480 y 640 × 360, con compresión de mayor calidad. El visor detecta cambios posteriores comparando la instantánea.
- Los resultados se escriben primero en temporales y reciben nombres distintos. La interfaz sirve el archivo terminado al reproductor y conserva el resultado anterior si hay un error.

## Riesgos

- Los eventos del navegador pueden llegar fuera de orden. Validar cada edición contra la revisión vigente y refrescar el elemento si se rechaza.
- FFmpeg puede tardar o faltar. Ejecutar fuera del bucle de interfaz y mostrar estado y errores.
- Un recorte puede cortar palabras. Mostrar duración disponible y advertir del recorte de narración antes de exportar.
- Las diferencias de códec pueden afectar la reproducción. Usar MP4 con formato de píxel compatible y comprobar con FFprobe.

## Migración

Mantener lectura de versión 1. No modificar archivos antiguos hasta guardar una edición. Conservar copia del proyecto anterior al migrar para permitir recuperación manual.
