# operation-progress Specification

## Purpose
Documentar el comportamiento de Video Studio para operation progress.

## Requirements

### Requirement: Estado persistente
El editor SHALL mantener visible el último mensaje de operación hasta que otra operación lo sustituya, incluyendo resultado o error.

#### Scenario: Operación prolongada
- **WHEN** se genera una vista previa, exportación o narración
- **THEN** el editor muestra actividad y avances medibles mientras espera
- **AND** conserva el resultado al terminar

#### Scenario: Error
- **WHEN** una operación falla
- **THEN** el editor conserva el mensaje de error y termina el indicador de actividad

#### Scenario: Espera sin medida
- **WHEN** una tarea prolongada carece de unidades medibles
- **THEN** el editor muestra actividad indeterminada

### Requirement: Nombre de exportación
El archivo exportado SHALL incluir el título seguro del vídeo y la fecha local con día, mes, año, hora y minuto.

#### Scenario: Colisión
- **WHEN** existe una exportación con el mismo nombre
- **THEN** se utiliza un sufijo único y se conserva el archivo existente

### Requirement: Cancelación de render
El editor SHALL ofrecer un botón Cancelar en la barra de operaciones mientras se genera una vista previa o una exportación. La petición SHALL detener el proceso de FFmpeg o FFprobe asociado a ese render y evitar iniciar nuevas fases de preparación. La interfaz seguirá ocupada hasta que concluya la limpieza, mostrará el resultado de cancelación y permitirá volver a iniciar el trabajo.

#### Scenario: Cancelar render activo
- **WHEN** se pulsa Cancelar durante un proceso de vista previa o exportación
- **THEN** se detiene el proceso activo, no se inicia otro proceso de esa operación y se muestra un mensaje de cancelación

#### Scenario: Cancelar durante preparación
- **WHEN** se cancela antes de iniciar un proceso o entre las fases Python
- **THEN** se detiene el montaje al comprobar la petición y no se publica el resultado

#### Scenario: Conservar archivos y montaje
- **WHEN** se cancela una exportación o vista previa antes de completar la salida
- **THEN** se eliminan sus archivos parciales y reserva exclusiva, se conserva el montaje y cualquier resultado anterior y no se entrega un MP4 incompleto

#### Scenario: Finalización concurrente y reintento
- **WHEN** el render se cancela mientras se completa o se intenta cancelar varias veces
- **THEN** si la salida ya se publicó se conserva como éxito; si se canceló antes se descarta, y al terminar la limpieza se permite iniciar otro render

### Requirement: Mensaje de montaje visual
El progreso SHALL usar un mensaje genérico al montar imágenes o vídeos.
#### Scenario: Montaje mixto
- **WHEN** se genera un montaje con visuales
- **THEN** el mensaje describe el montaje sin limitarlo a imágenes
