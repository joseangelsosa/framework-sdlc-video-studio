## ADDED Requirements
### Requirement: Secciones visibles sin proyecto
El editor SHALL conservar visibles Proyecto, Vista previa y Montaje con apariencia atenuada y controles inactivos cuando no haya proyecto. Nuevo proyecto SHALL permanecer disponible.

#### Scenario: Pantalla inicial atenuada
- **WHEN** se abre el editor sin proyecto
- **THEN** las tres secciones conservan su estructura atenuada y Montaje muestra pistas vacías sin aceptar acciones ni archivos

#### Scenario: Activar proyecto
- **WHEN** se crea o abre un proyecto
- **THEN** las secciones recuperan su aspecto y controles normales
