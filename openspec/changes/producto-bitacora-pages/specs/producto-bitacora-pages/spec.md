## ADDED Requirements
### Requirement: Bitácora de producto
El proyecto SHALL ofrecer un plan de producto con trazabilidad a especificaciones y cambios SDLC.
#### Scenario: Consultar evolución
- **WHEN** una persona consulta la bitácora
- **THEN** distingue capacidades, hitos, propuestas y evidencias del proceso
### Requirement: Sitio de producto
El proyecto SHALL publicar una página estática con capturas del editor real y ejemplos reproducibles.
#### Scenario: Explorar capacidades
- **WHEN** una persona visita el sitio
- **THEN** puede ampliar capturas y entender los flujos mostrados
#### Scenario: Publicar sitio
- **WHEN** se actualiza la rama principal con cambios del sitio
- **THEN** GitHub Pages sirve los archivos estáticos preparados
