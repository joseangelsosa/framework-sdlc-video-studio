# help-center Specification

## Purpose
Documentar el comportamiento de Video Studio para help center.

## Requirements

### Requirement: Índice de ayuda
La aplicación SHALL ofrecer un icono de ayuda junto al tema visual que abre un índice de temas.

#### Scenario: Consultar ayuda sin proyecto
- **WHEN** la persona pulsa ayuda sin haber abierto un proyecto
- **THEN** puede buscar y abrir temas del índice

### Requirement: Contenido organizado
La ayuda SHALL documentar las funciones actuales mediante temas con identificadores estables y contenido reutilizable.

#### Scenario: Abrir un tema
- **WHEN** se selecciona un tema
- **THEN** se muestra su contenido y se puede volver al índice

### Requirement: Mantenimiento funcional
El proceso de desarrollo SHALL actualizar la ayuda y verificar sus temas en cada cambio funcional.

#### Scenario: Modificar una función
- **WHEN** se implementa y revisa un cambio funcional
- **THEN** se actualiza la ayuda correspondiente y se comprueba su cobertura
