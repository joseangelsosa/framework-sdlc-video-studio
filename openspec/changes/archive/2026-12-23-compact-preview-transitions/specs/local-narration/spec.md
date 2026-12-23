# Narración automática

## MODIFIED Requirements

### Requirement: Estado y generación por bloque
La aplicación SHALL mostrar el estado de cada narración, generar automáticamente las pendientes al abrir el proyecto con la voz elegida y permitir editar y regenerar desde el modal del bloque.

#### Scenario: Bloque pendiente
- **WHEN** se abre un proyecto con bloques sin audio
- **THEN** se generan las narraciones pendientes y se muestra su estado

#### Scenario: Generación de pendientes
- **WHEN** se solicita generar narraciones pendientes
- **THEN** se generan las que faltan o están desactualizadas sin sustituir las listas

#### Scenario: Guion modificado
- **WHEN** cambia el guion después de generar audio
- **THEN** se indica que la narración está desactualizada y se puede regenerar con la misma voz
