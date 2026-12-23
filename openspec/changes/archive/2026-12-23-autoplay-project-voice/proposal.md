## Why

La vista previa se genera pero requiere reproducirla manualmente. El cambio de voz general solo reintenta bloques sin audio, por lo que las narraciones previamente generadas pueden quedarse desactualizadas.

## What Changes

- Reproducir la vista previa automáticamente al terminar correctamente su generación.
- Regenerar las narraciones de Kokoro y pendientes que conservan un clip de voz en el montaje al guardar una voz general diferente, conservando la elección específica de cada bloque y los audios importados existentes.
- Recalcular los tiempos de los subtítulos al cambiar la duración del audio, conservando los textos editados y el montaje manual.
- Preparar la versión del paquete 1.0.0 para la publicación posterior a la aceptación.

## Capabilities

### Modified Capabilities
- `guided-editor`: inicio de reproducción de nueva vista previa.
- `local-narration`: regeneración por cambio de voz general y recuperación de fallos.
- `voice-subtitles`: actualización de tiempos de frases durante regeneración.

## Impact

Reproductor NiceGUI, generación de narraciones, estados de voz, validación de salida, subtítulos, documentación, pruebas y versión del paquete.
