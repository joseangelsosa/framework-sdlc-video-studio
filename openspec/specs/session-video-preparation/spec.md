# session-video-preparation Specification

## Purpose
Preparar una copia ligera de la sesión conservando el vídeo original para el montaje.

## Requirements

### Requirement: Copia ligera y original
La aplicación SHALL preparar una copia ligera descargable de una grabación completa y permitir usar un original de la misma grabación al importar el ZIP de sesión.

#### Scenario: Preparar copia
- **WHEN** se carga una grabación y se solicita comprimir
- **THEN** se genera un MP4 sin recortes y se ofrece descargarlo

#### Scenario: Reutilizar original
- **WHEN** se importa el ZIP con el original usado para comprimir
- **THEN** los intervalos se aplican al original y se conservan sus recursos

#### Scenario: Seleccionar original
- **WHEN** se aporta por separado un original compatible
- **THEN** se aplica al montaje en lugar de la copia del ZIP

#### Scenario: Duración incompatible
- **WHEN** las duraciones difieren más de la tolerancia admitida
- **THEN** se rechaza la sustitución sin crear un proyecto parcial
