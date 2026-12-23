# Spec Delta

## MODIFIED Requirements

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

## ADDED Requirements

### Requirement: Vista previa bajo demanda

La aplicación SHALL ofrecer una acción Reload para generar y reproducir una vista previa MP4 de baja resolución y compresión rápida. Indicará cuándo los cambios aún no están incluidos en el visor.

#### Scenario: Recargar cambios
- **WHEN** se ajusta un tiempo y se pulsa Reload
- **THEN** el visor muestra la nueva versión comprimida al terminar el montaje

#### Scenario: Cambios durante el montaje
- **WHEN** se edita la línea de tiempo mientras se genera una vista previa
- **THEN** la aplicación indica que quedan cambios pendientes de recargar
