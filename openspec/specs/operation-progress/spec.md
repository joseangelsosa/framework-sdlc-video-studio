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
