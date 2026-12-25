# image-track-import Specification

## Purpose
Permite incorporar cortinillas desde el equipo al track visual.

## Requirements

### Requirement: Colocación automática
El editor SHALL colocar la imagen externa según su posición en el track visual sin solapar clips. Las imágenes y vídeos delimitan los huecos. En un hueco con visual anterior, la imagen empieza al terminar ese visual y termina al inicio del siguiente o dos segundos después si no hay siguiente.
#### Scenario: Antes del primer clip
- **WHEN** se suelta una imagen antes del primer clip visual
- **THEN** ocupa desde el inicio del vídeo hasta el primer clip
#### Scenario: Hueco intermedio
- **WHEN** se suelta en un hueco entre clips visuales
- **THEN** comienza al terminar el clip anterior y termina al inicio del siguiente
#### Scenario: Sobre un clip
- **WHEN** se suelta sobre un clip visual lejos de una frontera entre vídeo e imagen
- **THEN** se añade al final del último clip visual durante dos segundos
#### Scenario: Sin clip a la derecha
- **WHEN** se suelta después del último clip visual
- **THEN** comienza al terminar el último clip y dura dos segundos
#### Scenario: Track vacío
- **WHEN** se carga una imagen sin clips visuales
- **THEN** se añade durante dos segundos desde la posición válida

#### Scenario: Frontera entre vídeo e imagen
- **WHEN** se suelta una imagen a seis fotogramas o menos de una frontera contigua que incluye vídeo
- **THEN** se inserta en la frontera durante dos segundos y se desplazan los clips posteriores que colisionan con sus enlaces

### Requirement: Imagen independiente
La aplicación SHALL guardar la cortinilla sin exigir guion ni voz y permitir su edición temporal y recuperación.
#### Scenario: Guardar y abrir
- **WHEN** se guarda y reabre una cortinilla
- **THEN** se conserva la imagen y su duración sin narración
#### Scenario: Archivo inválido
- **WHEN** se carga un archivo incompatible
- **THEN** se informa del error y se conserva el montaje
#### Scenario: Fin manual
- **WHEN** la cortinilla supera el fin manual del vídeo
- **THEN** se amplía el fin para incluirla

### Requirement: Carga externa fiable
El editor SHALL enviar una imagen o vídeo soltado en la pista visual a la sesión actual, conservando la posición indicada. Si falla el envío SHALL comunicarlo.
#### Scenario: Archivo soltado
- **WHEN** se suelta un archivo válido sobre la pista visual
- **THEN** se envía al editor y se procesa en la posición indicada
#### Scenario: Error de carga
- **WHEN** falla el envío del archivo
- **THEN** se informa del error y se conserva el montaje
