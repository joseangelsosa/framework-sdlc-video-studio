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

### Requirement: Disolución entre imágenes
La aplicación SHALL aplicar una transición gradual entre imágenes consecutivas en la vista previa de vídeo y la exportación, conservando los tiempos de la línea de tiempo.

#### Scenario: Imágenes consecutivas
- **WHEN** dos imágenes se encuentran sin hueco
- **THEN** la imagen anterior se desvanece mientras aparece la siguiente

#### Scenario: Hueco temporal
- **WHEN** existe un hueco entre imágenes
- **THEN** se conserva el fondo negro del hueco
