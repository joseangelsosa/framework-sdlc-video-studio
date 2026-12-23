# video-rendering Specification

## Purpose
Produce vídeos locales reproducibles a partir de las imágenes y narraciones ordenadas del proyecto.

## Requirements

### Requirement: Exportación determinista

La aplicación SHALL montar la línea de tiempo guardada y exportar MP4 con H.264 y AAC a 30 fps. La resolución final predeterminada será 720p, con opciones inferiores y 1024 píxeles de ancho. Las imágenes conservarán sus proporciones mediante bandas cuando sea necesario.

#### Scenario: Dos escenas completas
- **WHEN** se exportan dos escenas completas en su orden inicial
- **THEN** el vídeo contiene sus imágenes y narraciones en el orden indicado con la duración correspondiente

#### Scenario: Dos bloques editados
- **WHEN** se exportan dos bloques con tiempos ajustados
- **THEN** el vídeo contiene las imágenes y narraciones en sus posiciones temporales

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

### Requirement: Mezcla de música y voz
La aplicación SHALL aplicar los niveles de voz y música a la vista previa y a la exportación, limitando la música a la duración del montaje.

#### Scenario: Música corta
- **WHEN** la música termina antes que su tramo en la línea de tiempo
- **THEN** se repite hasta el final del tramo sin alargar el vídeo

#### Scenario: Niveles iniciales
- **WHEN** se monta un proyecto con los niveles predeterminados
- **THEN** la ganancia de voz es 1 y la de música es 0.2

### Requirement: Vista previa bajo demanda

La aplicación SHALL ofrecer una acción Reload para generar y reproducir una vista previa MP4 de baja resolución y compresión rápida. Indicará cuándo los cambios aún no están incluidos en el visor.

#### Scenario: Recargar cambios
- **WHEN** se ajusta un tiempo y se pulsa Reload
- **THEN** el visor muestra la nueva versión comprimida al terminar el montaje

#### Scenario: Cambios durante el montaje
- **WHEN** se edita la línea de tiempo mientras se genera una vista previa
- **THEN** la aplicación indica que quedan cambios pendientes de recargar
