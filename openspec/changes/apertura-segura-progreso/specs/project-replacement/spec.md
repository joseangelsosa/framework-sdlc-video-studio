## ADDED Requirements
### Requirement: Sustitución segura
El editor SHALL ofrecer guardar, descartar o cancelar antes de sustituir un proyecto con cambios.
#### Scenario: Guardar antes de abrir
- **WHEN** la persona elige guardar
- **THEN** se prepara la descarga y solo después se abre el nuevo proyecto
#### Scenario: Descartar o cancelar
- **WHEN** la persona descarta o cancela
- **THEN** se libera la sesión anterior al abrir correctamente o se conserva al cancelar
#### Scenario: Apertura fallida
- **WHEN** el proyecto nuevo es inválido
- **THEN** se conserva la sesión anterior
