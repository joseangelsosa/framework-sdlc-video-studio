## MODIFIED Requirements

### Requirement: Marco de edición
La interfaz SHALL mantener un marco centrado de 16:9 con un tamaño mínimo y desplazamiento de toda la aplicación en ventanas pequeñas.

#### Scenario: Cambiar tamaño
- **WHEN** cambia el tamaño de la ventana
- **THEN** el marco conserva 16:9 y permite desplazarse si no cabe

#### Scenario: Acciones de salida
- **WHEN** se abre un proyecto en el editor
- **THEN** el visor en vivo está disponible y Exportar se muestra junto al visor

### Requirement: Marcas automáticas
El intervalo automático SHALL seguir los límites de los clips activos pertinentes de imagen, vídeo, voz y música hasta una edición manual.

#### Scenario: Editar montaje
- **WHEN** cambian los clips en modo automático
- **THEN** las marcas se recalculan a partir de sus límites

#### Scenario: Marcas manuales
- **WHEN** se modifica una marca manualmente
- **THEN** ambas marcas conservan sus valores y se puede recuperar el modo automático

#### Scenario: Generar salida
- **WHEN** se exporta el vídeo
- **THEN** el MP4 usa el intervalo seleccionado y el fade correspondiente
