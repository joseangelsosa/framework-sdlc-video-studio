## ADDED Requirements
### Requirement: Carga externa fiable
El editor SHALL enviar una imagen o vídeo soltado en la pista visual a la sesión actual, conservando la posición indicada. Si falla el envío SHALL comunicarlo.
#### Scenario: Archivo soltado
- **WHEN** se suelta un archivo válido sobre la pista visual
- **THEN** se envía al editor y se procesa en la posición indicada
#### Scenario: Error de carga
- **WHEN** falla el envío del archivo
- **THEN** se informa del error y se conserva el montaje
