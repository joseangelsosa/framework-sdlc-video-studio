## ADDED Requirements
### Requirement: Apertura directa de ZIP
El editor SHALL abrir el selector de archivos al pulsar Abrir y procesar el ZIP seleccionado sin otra confirmación de apertura.
#### Scenario: Selección de ZIP
- **WHEN** la persona selecciona un ZIP válido
- **THEN** el editor inicia la apertura y protege los cambios pendientes del proyecto anterior
#### Scenario: Cancelación
- **WHEN** la persona cancela el selector
- **THEN** el proyecto activo permanece intacto
#### Scenario: ZIP inválido
- **WHEN** el archivo seleccionado no es un proyecto válido
- **THEN** se informa del error y se conserva la sesión anterior
