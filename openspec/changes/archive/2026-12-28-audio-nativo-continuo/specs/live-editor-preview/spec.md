## ADDED Requirements
### Requirement: Continuidad del audio nativo
El visor SHALL mantener las pistas nativas activas sin buscar ni pausar repetidamente durante la reproducción.
#### Scenario: Imágenes y narración
- **WHEN** se reproduce un montaje de imágenes con narración y música
- **THEN** los retrasos del elemento de audio no provocan búsquedas ni pausas repetidas
#### Scenario: Búsqueda y reanudación
- **WHEN** se busca otra posición o se reanuda después de detener
- **THEN** las pistas se posicionan antes de continuar
#### Scenario: Bloqueo de salida
- **WHEN** Safari rechaza el inicio de una pista
- **THEN** el visor informa del fallo y permite reintentar
