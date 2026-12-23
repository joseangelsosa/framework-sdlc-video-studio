# Spec Delta

## ADDED Requirements

### Requirement: Persistencia temporal

La aplicación SHALL guardar posiciones y duraciones de imagen y audio con referencias al bloque y recuperar esos tiempos al abrir el proyecto.

#### Scenario: Reapertura de edición
- **WHEN** se guardan tiempos ajustados y se reabre el proyecto
- **THEN** las pistas y los guiones conservan sus asociaciones y posiciones

### Requirement: Proyectos anteriores

La aplicación SHALL abrir proyectos de escenas anteriores y convertir su orden y duración de audio en una línea de tiempo inicial sin perder referencias.

#### Scenario: Proyecto de escenas
- **WHEN** se abre un proyecto anterior con dos escenas completas
- **THEN** se organiza cada imagen y audio consecutivamente según la duración de su narración
