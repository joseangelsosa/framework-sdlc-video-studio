# Spec Delta

## ADDED Requirements

### Requirement: Mezcla de música y voz
La aplicación SHALL aplicar los niveles de voz y música a la vista previa y a la exportación, limitando la música a la duración del montaje.

#### Scenario: Música corta
- **WHEN** la música termina antes que su tramo en la línea de tiempo
- **THEN** se repite hasta el final del tramo sin alargar el vídeo

#### Scenario: Niveles iniciales
- **WHEN** se monta un proyecto con los niveles predeterminados
- **THEN** la ganancia de voz es 1 y la de música es 0.2
