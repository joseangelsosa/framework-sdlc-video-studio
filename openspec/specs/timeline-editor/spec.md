# timeline-editor Specification

## Purpose
Permite editar visualmente los tiempos de imágenes y narraciones y consultar el guion asociado a cada corte.

## Requirements

### Requirement: Pistas visuales

La aplicación SHALL mostrar pistas de imagen y audio sobre una escala temporal común junto al visor de vídeo.

#### Scenario: Proyecto organizado
- **WHEN** se abre un proyecto con bloques temporizados
- **THEN** cada elemento aparece en su pista en su posición y con su duración

### Requirement: Ajuste con el ratón

La aplicación SHALL permitir mover elementos y ajustar sus bordes de inicio y fin con el ratón, conservando los cambios.

#### Scenario: Ajuste de borde
- **WHEN** se arrastra un borde hasta un tiempo válido
- **THEN** se guarda el tiempo y se actualiza la longitud visible del elemento

#### Scenario: Tiempo inválido
- **WHEN** un ajuste produciría duración nula, tiempo negativo o solapamiento entre audios
- **THEN** se rechaza el ajuste y se conserva el tiempo anterior

### Requirement: Guion del corte

La aplicación SHALL mostrar el texto del guion asociado al elemento seleccionado.

#### Scenario: Selección de imagen
- **WHEN** se selecciona una imagen asociada a un bloque
- **THEN** se muestra el guion de ese bloque

### Requirement: Independencia de pistas

La aplicación SHALL permitir ajustar imágenes y audio de forma independiente, manteniendo su asociación con el bloque de contenido.

#### Scenario: Imagen desplazada
- **WHEN** se desplaza una imagen dentro de la línea de tiempo
- **THEN** su audio asociado conserva sus tiempos

### Requirement: Ajuste magnético de fronteras
La aplicación SHALL sugerir una frontera vertical al mover clips o arrastrar cualquiera de sus límites a una frontera cercana de otro elemento visible. Usará una tolerancia de ocho píxeles limitada a uno a seis fotogramas, elegirá una coincidencia válida y aplicará el fotograma exacto al soltar. La guía será temporal y el movimiento preservará las reglas de enlaces, empuje, duración y no solapamiento.

#### Scenario: Mover grupo cerca de otra frontera
- **WHEN** se desplaza un clip o selección enlazada cerca del inicio o fin de otro clip visible
- **THEN** se indica la frontera y se alinean los bordes al soltar conservando las distancias relativas

#### Scenario: Ajustar bordes izquierda y derecha
- **WHEN** se arrastra cualquiera de los bordes de un clip cerca de una frontera de otro elemento
- **THEN** se muestra una guía y el límite coincide exactamente al soltar

#### Scenario: Alejar o cancelar el gesto
- **WHEN** el puntero se aleja de la tolerancia o se cancela el gesto
- **THEN** se oculta la guía y se conserva la posición sin ajuste o la posición original según corresponda

#### Scenario: Frontera incompatible
- **WHEN** el ajuste crearía un solapamiento irresoluble o modificaría su propia frontera de destino
- **THEN** no se sugiere ese ajuste y se mantienen las restricciones existentes
