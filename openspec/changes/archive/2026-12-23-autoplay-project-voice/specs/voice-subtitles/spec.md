## ADDED Requirements

### Requirement: Actualización de frases por síntesis
Al regenerar una narración de Kokoro, la aplicación SHALL actualizar los subtítulos necesarios con la nueva duración del audio. Las frases automáticas se estimarán de nuevo. Si las frases son editadas manualmente se conservarán su texto, orden y posición proporcional, reajustando sus tiempos dentro de la nueva duración cuando cambie. La nueva narración y los subtítulos se asociarán juntos; el enlace, desplazamiento y estilo se conservarán.

#### Scenario: Duración diferente
- **WHEN** la regeneración altera la duración de un audio con subtítulos editados
- **THEN** los tiempos se reajustan en fotogramas válidos sin solapamiento, conservando el texto y sus ajustes

#### Scenario: Duración igual
- **WHEN** se regenera una narración de igual duración en fotogramas
- **THEN** se conservan las frases editadas y sus tiempos

#### Scenario: No se puede conservar el ajuste
- **WHEN** la nueva duración no permite conservar todas las frases en tiempos válidos
- **THEN** se informa del problema y se conserva la narración anterior y sus frases
