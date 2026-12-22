# project-management Specification

## Purpose
Permite organizar escenas y conservar sus entradas para reabrir proyectos y validar el montaje.

## Requirements

### Requirement: Persistencia de escenas
La aplicación SHALL crear, guardar y reabrir proyectos con título, escenas ordenadas, guion y referencias a imagen y audio.

#### Scenario: Reapertura
- **WHEN** se guarda y reabre un proyecto con dos escenas
- **THEN** se recuperan título, orden, textos y referencias

### Requirement: Validación previa
La aplicación SHALL impedir la exportación si faltan entradas o sus formatos son incompatibles e identificar la escena y el problema.

#### Scenario: Escena incompleta
- **WHEN** una escena carece de imagen o narración
- **THEN** la exportación queda bloqueada y se indica qué falta

#### Scenario: Archivo inválido
- **WHEN** una referencia no existe o su contenido no es compatible
- **THEN** se informa del archivo y la escena afectados
