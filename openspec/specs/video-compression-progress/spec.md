# video-compression-progress Specification

## Purpose
Comunicar el progreso de compresión y bloquear las acciones incompatibles durante la preparación del vídeo.

## Requirements

### Requirement: Avance de preparación del vídeo
La aplicación SHALL mostrar el estado de preparación y bloquear las acciones de la interfaz mientras se procesa el vídeo original.

#### Scenario: Compresión en curso
- **WHEN** FFmpeg comprime el vídeo original
- **THEN** se muestra el porcentaje calculado con su reloj y el diálogo impide interactuar con el modal subyacente

#### Scenario: Preparación terminada
- **WHEN** la preparación termina correctamente
- **THEN** se cierra el diálogo y se habilitan las acciones de la copia preparada

#### Scenario: Error de preparación
- **WHEN** falla la preparación
- **THEN** se cierra el diálogo, se informa del error y se permite reintentar
