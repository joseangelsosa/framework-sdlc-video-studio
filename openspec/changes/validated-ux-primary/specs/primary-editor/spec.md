## ADDED Requirements
### Requirement: Editor principal
Video Studio MUST iniciar la UX validada conectada a proyectos reales.

#### Scenario: Inicio
- **WHEN** se ejecuta video_studio.ui
- **THEN** se presenta la UX validada y queda disponible la interfaz anterior.

#### Scenario: Edición
- **WHEN** se editan clips y configuraciones
- **THEN** el dominio valida las operaciones y se actualizan pistas e historial.

#### Scenario: Archivos
- **WHEN** se abren, guardan o exportan proyectos
- **THEN** se utilizan los formatos y motores existentes y se informan los errores.

#### Scenario: Reproducción
- **WHEN** se reproduce el montaje
- **THEN** imagen y audio siguen los tiempos y la visibilidad del proyecto.
