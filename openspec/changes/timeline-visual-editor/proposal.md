# Propuesta

## Motivo

El montaje actual encadena escenas con duración fija según el audio. El responsable necesita ajustar imágenes y narraciones visualmente y revisar una versión ligera antes de exportar el vídeo final.

## Cambios

- Incorporar un visor y una línea de tiempo con pistas de imagen y audio, selección de guion y ajuste de tiempos con el ratón.
- Importar bloques de contenido organizados mediante un contrato JSON y ofrecer un prompt reutilizable para generar guiones e imágenes con una IA externa.
- Generar narraciones locales por bloque y conservar sus archivos y tiempos.
- Regenerar bajo demanda una vista previa comprimida y exportar el vídeo final con mayor calidad. Usar 720p por defecto para la salida final y ofrecer resoluciones menores y 1024 píxeles de ancho.
- Mantener la lectura de proyectos existentes y guardar la edición temporal.

## Capacidades

### Nuevas

- `timeline-editor`: edición visual y sincronización de elementos en pistas.

### Modificadas

- `content-exchange`: prompt reutilizable, contrato e importación de bloques.
- `project-management`: persistencia de tiempos y compatibilidad con proyectos anteriores.
- `local-narration`: síntesis individual y por bloques del proyecto.
- `video-rendering`: vista previa y exportación desde los tiempos editados.

## Impacto

Cambian el modelo de proyecto, la interfaz NiceGUI y los servicios Python de intercambio, síntesis y montaje FFmpeg. No se requieren servicios de IA remotos ni nuevas dependencias para el diseño propuesto.
