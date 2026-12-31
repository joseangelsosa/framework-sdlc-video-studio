## ADDED Requirements
### Requirement: Suite visible desde el móvil
El visor SHALL registrar una suite del editor con una instancia aislada.

#### Scenario: Navegación del editor
- **WHEN** la persona conecta el visor
- **THEN** la suite comprueba Nuevo, Abrir y los iconos de proyecto en el editor real

#### Scenario: Vista móvil
- **WHEN** la suite cambia el tamaño de la página
- **THEN** los controles de cabecera siguen accesibles

#### Scenario: Aislamiento
- **WHEN** finaliza la suite
- **THEN** se detiene el servidor temporal sin modificar proyectos existentes
