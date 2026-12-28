## ADDED Requirements

### Requirement: Volumen maestro de vista previa
El visor SHALL ofrecer un volumen maestro independiente de las pistas y la exportación y mostrar el nivel de la mezcla cuando esté disponible.

#### Scenario: Ajuste de volumen
- **WHEN** la persona cambia el volumen durante la reproducción
- **THEN** la mezcla cambia inmediatamente y el medidor refleja la señal resultante

#### Scenario: Medidor no disponible
- **WHEN** el navegador carece de análisis de audio
- **THEN** el visor permite ajustar el volumen compatible e indica que el medidor no está disponible

### Requirement: Detención desde el botón principal
El visor SHALL alternar el botón principal entre reproducir y detener.

#### Scenario: Detener y reanudar
- **WHEN** la persona pulsa Stop durante la reproducción
- **THEN** se detienen las fuentes y el cursor se conserva para reanudar
