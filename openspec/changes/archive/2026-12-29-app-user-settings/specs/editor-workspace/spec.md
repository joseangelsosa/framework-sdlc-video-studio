## MODIFIED Requirements
### Requirement: Tema
La interfaz SHALL iniciar en modo oscuro sin preferencia guardada y recuperar el tema elegido en aperturas posteriores.
#### Scenario: Cambiar tema
- **WHEN** se pulsa el selector de tema
- **THEN** la interfaz cambia entre claro y oscuro y guarda la elección
#### Scenario: Nueva sesión
- **WHEN** se inicia el editor
- **THEN** se usa el tema guardado o el oscuro si no existe preferencia
