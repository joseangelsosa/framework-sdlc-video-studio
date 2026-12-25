## ADDED Requirements
### Requirement: Miniatura de vídeo
El editor SHALL mostrar el primer fotograma visible de cada fragmento de vídeo.
#### Scenario: Vídeo dividido
- **WHEN** se divide un vídeo
- **THEN** cada fragmento muestra el fotograma correspondiente a su inicio fuente
#### Scenario: Fuente ausente
- **WHEN** no se puede obtener el fotograma
- **THEN** se conserva la etiqueta del clip
