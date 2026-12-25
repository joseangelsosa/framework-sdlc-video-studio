# Proposal

## Why
El editor solo admite imágenes como contenido visual; se necesitan vídeos editables y cortes que se mantengan al guardar y generar el montaje.

## What Changes
- Activar Editar vídeo para crear un proyecto vacío e importar un vídeo por arrastre en proyectos nuevos o existentes.
- Compartir una pista visual sin superposiciones entre imágenes y vídeos y añadir una pista de audio de vídeo compartida.
- Insertar magnéticamente y desplazar clips y enlaces; dividir clips editables, conservar sus tiempos fuente y su relación con guion y subtítulos.
- Hacer configurables por frontera las disoluciones visuales, activas por defecto, y aplicar el montaje en vista previa y exportación.
- Conservar medios y edición en el ZIP y ofrecer controles de audio, historial y ayuda actualizada.

## Capabilities

### New Capabilities
- `video-clip-editing`: importación, inserción, edición y audio de vídeo en el editor.
- `timeline-splitting`: división de clips y conservación de referencias y enlaces.

### Modified Capabilities
- `video-rendering`: renderizado de vídeos, audio de vídeo y disoluciones configurables.
- `voice-subtitles`: división de voz y subtítulos y regeneración de narraciones divididas.
- `project-management`: persistencia y recuperación de vídeos y estado de edición.

## Impact
Editor y línea de tiempo, modelo y formato de proyecto, importación de recursos, renderizado FFmpeg, historial y catálogo de operaciones, ayuda y pruebas. No se incluyen capas visuales simultáneas, composición vídeo sobre vídeo ni publicación.
