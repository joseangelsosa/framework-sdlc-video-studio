# Montaje compacto con transiciones

## Why

El editor requiere desplazamiento vertical y separa la edición del bloque de las pistas. El usuario necesita revisar imágenes y vídeo mientras monta en una sola pantalla.

## What Changes

- Mostrar la vista previa junto al título, con imágenes del montaje hasta generar un vídeo de ejemplo.
- Generar automáticamente narraciones pendientes con la voz elegida.
- Abrir un modal al seleccionar un bloque para editar el guion y regenerar su audio.
- Mantener la pantalla sin desplazamiento vertical y permitir desplazamiento horizontal de las pistas.
- Aplicar una transición de disolución entre imágenes consecutivas en vista previa y exportación.

## Capabilities

### New Capabilities
Ninguna.

### Modified Capabilities
- `guided-editor`: disposición de pantalla y edición en modal.
- `local-narration`: generación automática al abrir el proyecto.
- `video-rendering`: disolución entre imágenes.

## Impact

Interfaz, generación de narración y montaje FFmpeg. Se conservan tiempos y archivos existentes.
