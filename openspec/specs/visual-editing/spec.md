# visual-editing Specification

## Purpose
Permite identificar las imágenes y configurar los fundidos visuales del vídeo.

## Requirements

### Requirement: Miniaturas de imagen
El editor SHALL mostrar una miniatura proporcional de la imagen en cada clip visual disponible.

#### Scenario: Imagen disponible
- **WHEN** un clip tiene una imagen accesible
- **THEN** su bloque muestra la imagen y conserva los controles de ajuste y selección

#### Scenario: Imagen ausente
- **WHEN** la referencia falta o es inválida
- **THEN** se muestra la etiqueta del bloque y el editor sigue funcionando

### Requirement: Colores de entrada y salida
El proyecto SHALL permitir elegir colores RGB independientes para inicio y fin. Los colores black y white anteriores siguen siendo válidos. Los proyectos sin colores guardados usan negro. Las preferencias inicializan proyectos nuevos y no cambian proyectos existentes.

#### Scenario: Guardar colores
- **WHEN** se cambia un color y se reabre el proyecto
- **THEN** se recupera la selección independiente

#### Scenario: Proyecto anterior
- **WHEN** se abre un proyecto sin colores guardados
- **THEN** ambos colores son negros

#### Scenario: Color inválido
- **WHEN** se recibe un valor que no es black, white o un color RGB válido
- **THEN** se rechaza el valor

### Requirement: Disolución en los extremos
La exportación SHALL disolver desde el color inicial y hacia el color final dentro del intervalo de salida sin alterar su duración.

#### Scenario: Salida normal
- **WHEN** se exporta el vídeo
- **THEN** comienza en el color inicial y termina en el color final con fundidos de hasta medio segundo

#### Scenario: Intervalo corto
- **WHEN** el intervalo dura menos de un segundo
- **THEN** los fundidos se limitan a la mitad del intervalo y un único fotograma usa el color inicial

### Requirement: Miniatura de vídeo
El editor SHALL mostrar el primer fotograma visible de cada fragmento de vídeo.
#### Scenario: Vídeo dividido
- **WHEN** se divide un vídeo
- **THEN** cada fragmento muestra el fotograma correspondiente a su inicio fuente
#### Scenario: Fuente ausente
- **WHEN** no se puede obtener el fotograma
- **THEN** se conserva la etiqueta del clip
