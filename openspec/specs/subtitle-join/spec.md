# subtitle-join Specification

## Purpose
TBD - created by archiving change union-magnetica-clic. Update Purpose after archive.

## Requirements

### Requirement: Unión por clic
El editor SHALL permitir unir una frase con la anterior desde un botón contextual de imán sin mover bloques.
#### Scenario: Seleccionar y unir
- **WHEN** se selecciona una frase con anterior y se pulsa el imán
- **THEN** se fusionan texto e intervalo en orden sin duplicar texto ni mover la narración
#### Scenario: Primera frase
- **WHEN** se selecciona la primera frase
- **THEN** no se ofrece el imán de unión
#### Scenario: Deshacer
- **WHEN** se deshace la unión
- **THEN** se recuperan ambos bloques y sus tiempos
