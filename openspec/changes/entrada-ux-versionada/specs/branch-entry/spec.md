## ADDED Requirements
### Requirement: Entrada de interfaz versionada
El comando habitual SHALL abrir directamente la interfaz versionada de la rama.

#### Scenario: Arranque habitual
- **WHEN** se ejecuta video_studio.ui sin opciones de compatibilidad
- **THEN** se invoca el lanzador de la interfaz versionada

#### Scenario: Menú Abrir
- **WHEN** se consulta el menú Nuevo de la interfaz
- **THEN** aparece Abrir proyecto como en el código versionado

#### Scenario: Compatibilidad
- **WHEN** se selecciona un editor anterior explícitamente
- **THEN** se conserva su punto de entrada
