## ADDED Requirements

### Requirement: Modelos configurables

La aplicación SHALL guardar los nombres de modelos de la conexión y permitir elegirlos en el chat.

#### Scenario: Guardar modelos
- **WHEN** la persona guarda varios nombres
- **THEN** la configuración conserva los nombres únicos y los muestra al abrir el configurador

#### Scenario: Seleccionar modelo
- **WHEN** la persona elige un modelo en el chat y envía un mensaje
- **THEN** la petición usa ese identificador y conserva el historial

#### Scenario: Configuración anterior
- **WHEN** existe una configuración con un único modelo
- **THEN** el chat puede seleccionar ese modelo al leerla
