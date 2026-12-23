# voice-subtitles Specification

## Purpose
Documentar el comportamiento de Video Studio para voice subtitles.

## Requirements

### Requirement: Frases vinculadas
La aplicación SHALL derivar frases editables del guion y estimar sus tiempos sobre el audio fuente. La pista seguirá movimientos y recortes de voz.

#### Scenario: Mover o recortar voz
- **WHEN** se mueve o recorta un clip de voz
- **THEN** los subtítulos siguen el intervalo audible

#### Scenario: Editar frases
- **WHEN** se modifican texto o tiempos de una frase
- **THEN** se validan y guardan los cambios para el proyecto

### Requirement: Presentación integrada
La aplicación SHALL mostrar subtítulos sobre la zona inferior de la imagen con fondo semitransparente y tamaño configurable.

#### Scenario: Vista previa y exportación
- **WHEN** se genera la vista previa o el vídeo final
- **THEN** se integra la misma presentación sincronizada con la voz

#### Scenario: Configurar tamaño
- **WHEN** se ajusta el tamaño o se desactivan los subtítulos
- **THEN** la vista de muestra refleja la configuración y el vídeo la respeta
