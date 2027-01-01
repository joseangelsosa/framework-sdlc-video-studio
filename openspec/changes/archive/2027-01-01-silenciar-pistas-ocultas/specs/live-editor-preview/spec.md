## ADDED Requirements
### Requirement: Silencio de pistas ocultas
La vista previa SHALL silenciar las pistas de narración, música y audio de vídeo cuando estén ocultas y restaurar su sonido al mostrarlas si están activadas.
#### Scenario: Ocultar durante la reproducción
- **WHEN** se oculta una pista de audio durante la reproducción
- **THEN** deja de sonar sin afectar a las demás pistas
#### Scenario: Mostrar una pista
- **WHEN** se muestra una pista oculta
- **THEN** vuelve a sonar desde la posición actual si está activada y conserva su volumen
#### Scenario: Carga pendiente
- **WHEN** se oculta una pista mientras se prepara su audio
- **THEN** la carga no inicia sonido para la pista oculta
#### Scenario: Pista desactivada
- **WHEN** se muestra una pista desactivada
- **THEN** permanece en silencio
