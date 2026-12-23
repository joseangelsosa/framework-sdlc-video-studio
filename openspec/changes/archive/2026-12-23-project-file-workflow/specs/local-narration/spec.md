## MODIFIED Requirements

### Requirement: Estado y generación por bloque
La aplicación SHALL mostrar el estado de cada narración, generar automáticamente las pendientes al crear el montaje desde el paquete de contenido con la voz elegida y permitir editar y regenerar desde el modal del bloque. Al abrir un archivo de proyecto recuperará las narraciones y los pendientes conservando sus estados.

#### Scenario: Bloque pendiente
- **WHEN** se crea el montaje desde un ZIP de contenido con bloques sin audio
- **THEN** se generan las narraciones pendientes y se muestra su estado

#### Scenario: Reabrir bloque pendiente
- **WHEN** se abre un ZIP de proyecto que contiene un bloque pendiente y otro con voz guardada
- **THEN** se conservan ambos estados hasta solicitar una narración

#### Scenario: Generación de pendientes
- **WHEN** se solicita generar narraciones pendientes
- **THEN** se generan las que faltan o están desactualizadas sin sustituir las listas

#### Scenario: Guion modificado
- **WHEN** cambia el guion después de generar audio
- **THEN** se indica que la narración está desactualizada y se puede regenerar con la misma voz
