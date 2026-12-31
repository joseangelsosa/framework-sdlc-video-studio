## ADDED Requirements
### Requirement: Altavoz único por pista
El editor SHALL mostrar un único altavoz de volumen en Audio vídeo y Música.
#### Scenario: Audio vídeo
- **WHEN** se muestra la pista Audio vídeo
- **THEN** aparecen el ojo y el botón de volumen
#### Scenario: Música
- **WHEN** se muestra la pista Música
- **THEN** aparecen el ojo, el volumen y añadir música

#### Scenario: Activación de audio
- **WHEN** la persona abre el volumen de una pista
- **THEN** puede activar o desactivar su audio sin añadir otro altavoz a la pista
