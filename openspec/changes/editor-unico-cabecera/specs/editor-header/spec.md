## ADDED Requirements
### Requirement: Cabecera del editor único
La cabecera SHALL ofrecer Nuevo para crear, Abrir para abrir directamente y acciones del proyecto mediante iconos.

#### Scenario: Nuevo y Abrir
- **WHEN** se usa la cabecera
- **THEN** Nuevo muestra las opciones de creación y Abrir abre directamente el diálogo de apertura

#### Scenario: Acciones por iconos
- **WHEN** se necesitan acciones del proyecto
- **THEN** se accede mediante botones accesibles sin un menú Proyecto

### Requirement: Entrada única
El comando habitual SHALL iniciar el editor conectado.

#### Scenario: Arranque único
- **WHEN** se ejecuta video_studio.ui
- **THEN** se inicia el editor conectado sin seleccionar versiones alternativas
