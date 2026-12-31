## ADDED Requirements
### Requirement: Espacio de trabajo conectado
El editor SHALL mostrar recursos del proyecto, visor e inspector junto al montaje real.

#### Scenario: Seleccionar recurso
- **WHEN** la persona selecciona un recurso del proyecto
- **THEN** el montaje y el inspector reflejan la selección

#### Scenario: Sin proyecto
- **WHEN** la aplicación inicia sin proyecto
- **THEN** se conservan las acciones de creación y apertura y los controles dependientes quedan inactivos

#### Scenario: Ventana estrecha
- **WHEN** disminuye el ancho disponible
- **THEN** los paneles se reorganizan y las acciones siguen accesibles

#### Scenario: Editar selección
- **WHEN** la persona edita una propiedad desde el inspector
- **THEN** se utiliza la operación existente y se conservan las reglas de montaje y guardado

### Requirement: Entradas independientes
La aplicación SHALL conservar la entrada original y ofrecer una entrada independiente para la interfaz modernizada.

#### Scenario: Iniciar cada interfaz
- **WHEN** la persona ejecuta video_studio.ui o video_studio.ui_modern
- **THEN** se abre la interfaz correspondiente con las mismas operaciones de negocio
