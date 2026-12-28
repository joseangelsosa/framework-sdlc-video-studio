## ADDED Requirements
### Requirement: Salida nativa en Safari
El visor SHALL reproducir las pistas mediante elementos de audio nativos en Safari sin duplicar la salida Web Audio.
#### Scenario: Reproducción mixta
- **WHEN** se reproduce voz, música y audio de vídeo
- **THEN** cada pista activa conserva su volumen y posición
#### Scenario: Bloqueo del navegador
- **WHEN** Safari impide iniciar el audio nativo
- **THEN** el visor informa del fallo y permite reintentar
#### Scenario: Detención
- **WHEN** se detiene o se busca otra posición
- **THEN** se detienen los elementos anteriores y se conserva la posición elegida
