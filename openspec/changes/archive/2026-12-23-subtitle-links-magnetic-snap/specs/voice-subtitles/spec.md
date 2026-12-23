## MODIFIED Requirements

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
