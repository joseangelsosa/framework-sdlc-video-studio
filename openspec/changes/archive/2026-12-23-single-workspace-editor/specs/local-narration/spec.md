# Narración desde el montaje

## MODIFIED Requirements

### Requirement: Estado y generación por bloque
La aplicación SHALL mostrar si la narración está pendiente, generándose, lista o desactualizada. Seleccionar un bloque SHALL permitir editar su guion. Generar o regenerar SHALL usar el texto guardado del bloque.

#### Scenario: Bloque pendiente
- **WHEN** se selecciona un bloque sin audio, se cambia su guion y se pulsa Generar narración
- **THEN** se sintetiza el texto editado

#### Scenario: Generación de pendientes
- **WHEN** se solicita generar narraciones pendientes
- **THEN** se generan las que faltan o están desactualizadas sin sustituir las listas

#### Scenario: Guion modificado
- **WHEN** cambia el guion después de generar audio
- **THEN** se indica que la narración está desactualizada
