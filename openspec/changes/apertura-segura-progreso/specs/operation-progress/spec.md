## MODIFIED Requirements
### Requirement: Estado persistente
El editor SHALL mostrar actividad durante las operaciones que requieren espera y conservar el último resultado o error.
#### Scenario: Operación prolongada
- **WHEN** se abre, guarda, importa o exporta un proyecto
- **THEN** se muestra actividad y el avance medible cuando esté disponible
#### Scenario: Error
- **WHEN** una operación falla
- **THEN** termina el indicador y queda visible el error

#### Scenario: Espera sin medida
- **WHEN** una tarea prolongada carece de unidades medibles
- **THEN** el editor muestra actividad indeterminada
