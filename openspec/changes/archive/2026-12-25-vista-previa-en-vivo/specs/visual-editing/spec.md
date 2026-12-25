## MODIFIED Requirements

### Requirement: Disolución en los extremos
La exportación SHALL disolver desde el color inicial y hacia el color final dentro del intervalo de salida sin alterar su duración.

#### Scenario: Salida normal
- **WHEN** se exporta el vídeo
- **THEN** comienza en el color inicial y termina en el color final con fundidos de hasta medio segundo

#### Scenario: Intervalo corto
- **WHEN** el intervalo dura menos de un segundo
- **THEN** los fundidos se limitan a la mitad del intervalo y un único fotograma usa el color inicial
