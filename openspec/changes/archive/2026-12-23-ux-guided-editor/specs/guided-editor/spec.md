# Editor guiado

## ADDED Requirements

### Requirement: Pasos visibles
La aplicación SHALL presentar los pasos de contenido, narración, montaje y salida con una acción principal y un estado comprensible.

#### Scenario: Proyecto recién importado
- **WHEN** se abre un proyecto sin narraciones
- **THEN** se identifica el paso de narración y los bloques pendientes

### Requirement: Información del bloque
La aplicación SHALL agrupar imagen, guion, voz y estado de narración del bloque seleccionado.

#### Scenario: Selección de bloque
- **WHEN** se selecciona un bloque
- **THEN** sus datos y acciones aparecen juntos

### Requirement: Escala temporal y audio visible
La aplicación SHALL permitir ampliar y reducir la escala de la línea de tiempo sin modificar los tiempos guardados y mostrar clips de audio solo cuando exista audio asociado.

#### Scenario: Reducir escala
- **WHEN** el usuario reduce el zoom
- **THEN** las barras ocupan menos espacio y conservan sus tiempos

#### Scenario: Audio pendiente
- **WHEN** un bloque carece de audio
- **THEN** su barra de audio no se muestra
