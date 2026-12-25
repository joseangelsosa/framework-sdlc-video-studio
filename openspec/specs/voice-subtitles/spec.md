# voice-subtitles Specification

## Purpose
Documentar el comportamiento de Video Studio para voice subtitles.

## Requirements

### Requirement: Frases vinculadas
La aplicación SHALL derivar frases editables del guion y estimar sus tiempos sobre el audio fuente. La pista SHALL seguir los recortes de voz y permitir separar el desplazamiento del grupo completo de subtítulos mediante un enlace por narración, activo inicialmente. Los tiempos fuente de las frases se mantendrán al desplazar el grupo.

#### Scenario: Mover o recortar voz
- **WHEN** se mueve o recorta un clip de voz con subtítulos enlazados
- **THEN** los subtítulos siguen su desplazamiento y el intervalo audible

#### Scenario: Movimiento independiente
- **WHEN** se desactiva el enlace y se desplaza la voz o los subtítulos
- **THEN** el otro elemento conserva su posición y las frases siguen el intervalo fuente con el desplazamiento guardado

#### Scenario: Recortes sincronizados
- **WHEN** se recorta un borde de la voz o el grupo de subtítulos, estén enlazados o separados
- **THEN** ambos tienen el mismo recorte y conservan la diferencia de posición

#### Scenario: Editar frases
- **WHEN** se modifican texto o tiempos de una frase
- **THEN** se validan y guardan los cambios para el proyecto

#### Scenario: Reapertura y salida
- **WHEN** se guarda y reabre un proyecto con los subtítulos desplazados
- **THEN** el enlace, desplazamiento y frases se conservan y la vista previa y la exportación usan el nuevo tiempo dentro del intervalo de salida

#### Scenario: División con desplazamiento independiente
- **WHEN** se divide una voz o grupo de subtítulos con desplazamiento independiente
- **THEN** se divide el otro en el instante equivalente de su fuente y se conserva la diferencia de posición

#### Scenario: Frase dividida
- **WHEN** un corte atraviesa una frase
- **THEN** se conserva una copia en cada fragmento visible y se editan independientemente

### Requirement: Presentación integrada
La aplicación SHALL mostrar subtítulos sobre la zona inferior de la imagen con fondo semitransparente y tamaño configurable.

#### Scenario: Vista previa y exportación
- **WHEN** se genera la vista previa o el vídeo final
- **THEN** se integra la misma presentación sincronizada con la voz

#### Scenario: Configurar tamaño
- **WHEN** se ajusta el tamaño o se desactivan los subtítulos
- **THEN** la vista de muestra refleja la configuración y el vídeo la respeta

### Requirement: Actualización de frases por síntesis
Al regenerar una narración de Kokoro que no está dividida, la aplicación SHALL actualizar los subtítulos necesarios con la nueva duración del audio. Las frases automáticas se estimarán de nuevo. Si las frases son editadas manualmente se conservarán su texto, orden y posición proporcional, reajustando sus tiempos dentro de la nueva duración cuando cambie. La nueva narración y los subtítulos se asociarán juntos; el enlace, desplazamiento y estilo se conservarán.

#### Scenario: Duración diferente
- **WHEN** la regeneración altera la duración de un audio con subtítulos editados
- **THEN** los tiempos se reajustan en fotogramas válidos sin solapamiento, conservando el texto y sus ajustes

#### Scenario: Duración igual
- **WHEN** se regenera una narración de igual duración en fotogramas
- **THEN** se conservan las frases editadas y sus tiempos

#### Scenario: No se puede conservar el ajuste
- **WHEN** la nueva duración no permite conservar todas las frases en tiempos válidos
- **THEN** se informa del problema y se conserva la narración anterior y sus frases

#### Scenario: Voz dividida con duración insuficiente
- **WHEN** una voz dividida regenerada no cubre un tramo fuente usado
- **THEN** se conserva la grabación anterior y el montaje, se informa y se puede reintentar; si la anterior tampoco cubre algún tramo, este se reproduce en silencio
