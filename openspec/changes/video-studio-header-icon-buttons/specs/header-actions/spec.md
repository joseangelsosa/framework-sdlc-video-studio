## ADDED Requirements
### Requirement: Botones de cabecera
La cabecera MUST mostrar las acciones mediante botones de icono de dimensiones uniformes con nombres accesibles.

#### Scenario: Abrir acciones
- **WHEN** la persona activa Configuración, Idioma, Ayuda, Información o Guía de controles
- **THEN** se abre el panel correspondiente y el botón conserva su nombre accesible

#### Scenario: Ventana estrecha
- **WHEN** disminuye el ancho de la ventana
- **THEN** los botones mantienen sus dimensiones y se adaptan sin ocultar acciones

#### Scenario: Identificar con teclado y puntero
- **WHEN** la persona enfoca o pasa el puntero sobre un botón de cabecera
- **THEN** el botón tiene nombre accesible, ayuda contextual y foco visible
- **AND** Tema conserva su acción y comparte las dimensiones de los demás botones
