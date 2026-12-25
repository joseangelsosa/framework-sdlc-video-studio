## Why

El editor exige generar un MP4 para escuchar y revisar cambios del montaje. Ese flujo recorta la salida por las marcas de exportación e impide revisar el contenido exterior en el mismo visor.

## What Changes

- Sustituir la generación manual de vista previa por un visor en vivo sincronizado con el cursor del montaje.
- Mover el cursor para inspeccionar el fotograma correspondiente y usar Espacio para reproducir o pausar desde el cursor.
- Revisar todo el montaje, incluidas las partes fuera de las marcas, con imágenes, vídeo, voz, audio de vídeo, música, subtítulos y disoluciones configuradas.
- Mantener la exportación MP4 determinista con los límites, ajustes y cancelación actuales. Las cortinillas de los extremos y el fundido final de música se aplican al exportar.

## Capabilities

### New Capabilities

- `live-editor-preview`: Inspeccionar y reproducir el montaje actual en el visor sin esperar a generar un MP4 completo.

### Modified Capabilities

- `video-rendering`: Retirar la acción de generación manual de vista previa del editor.
- `guided-editor`: Actualizar la descripción del contenido que se muestra en el visor al abrir o editar.
- `editor-workspace`: Distinguir los controles de revisión del montaje de la exportación.
- `visual-editing`: Reservar los fundidos de los extremos para la salida exportada.
- `operation-progress`: Mantener el progreso y cancelación de la exportación tras retirar la generación manual de vista previa.

## Impact

SemVer mayor al publicar. La generación de vista previa MP4 es un flujo documentado que se sustituye por revisión en vivo. Se requiere adaptar ese uso al cursor y a Espacio. Los ZIP existentes, sus ajustes y el MP4 exportado siguen siendo utilizables. Afecta al visor, la línea de tiempo, el catálogo de operaciones y los temas de ayuda.
