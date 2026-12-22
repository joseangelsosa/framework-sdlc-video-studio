# video-rendering Specification

## Purpose
Produce vídeos locales reproducibles a partir de las imágenes y narraciones ordenadas del proyecto.

## Requirements

### Requirement: Exportación determinista
La aplicación SHALL montar escenas en orden con la duración de sus narraciones y exportar MP4 de 1920 × 1080 a 30 fps con H.264 y AAC, ajustando imágenes sin deformarlas mediante bandas cuando sea necesario.

#### Scenario: Dos escenas completas
- **WHEN** se exportan dos escenas válidas
- **THEN** el vídeo contiene sus imágenes y narraciones en el orden indicado con la duración correspondiente

#### Scenario: Fallo de montaje
- **WHEN** FFmpeg falla o no está disponible
- **THEN** la aplicación comunica el error y evita presentar un archivo incompleto como resultado
