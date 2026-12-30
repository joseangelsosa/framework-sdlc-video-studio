## MODIFIED Requirements
### Requirement: Tarjetas compactas
Las acciones de creación y proyecto SHALL estar disponibles mediante controles compactos y menús accesibles desde la cabecera y el espacio de recursos.
#### Scenario: Ventana amplia
- **WHEN** aumenta el ancho de la ventana
- **THEN** los controles mantienen dimensiones legibles y el visor aprovecha el espacio adicional
#### Scenario: Ventana estrecha
- **WHEN** disminuye el ancho disponible
- **THEN** los paneles se reorganizan y las acciones siguen accesibles
#### Scenario: Estados de proyecto
- **WHEN** se abre o se cierra un proyecto
- **THEN** las acciones se habilitan o deshabilitan según corresponda

### Requirement: Espacio de trabajo adaptable
La aplicación SHALL mantener el visor en 16:9 y reservar espacio para el montaje en una ventana de escritorio.
#### Scenario: Escritorio
- **WHEN** hay espacio suficiente
- **THEN** el montaje ocupa el espacio vertical restante bajo los paneles
#### Scenario: Altura reducida
- **WHEN** la ventana no dispone de altura suficiente
- **THEN** el contenido sigue accesible mediante desplazamiento
