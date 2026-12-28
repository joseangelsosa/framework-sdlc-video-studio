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

### Requirement: Recolocación de visuales
El editor SHALL permitir mover un visual entre otros, conservando su posición de destino cuando hay espacio y desplazando hacia la derecha los clips que colisionan y sus enlaces.
#### Scenario: Mover a un hueco
- **WHEN** se mueve una imagen a un hueco suficiente entre vídeo e imagen
- **THEN** se coloca en el destino sin desplazar los clips anteriores
#### Scenario: Colisión en el destino
- **WHEN** el destino alcanza otro visual
- **THEN** se ajusta al borde cercano y se empujan los clips posteriores necesarios con sus enlaces

### Requirement: Navegación durante edición
El editor SHALL permitir reducir la escala hasta un píxel por segundo y desplazar gradualmente la vista al arrastrar un clip cerca de los bordes horizontales.
#### Scenario: Zoom lejano
- **WHEN** se reduce repetidamente el zoom
- **THEN** se alcanza la escala mínima y se conserva al guardar y abrir
#### Scenario: Arrastre al borde
- **WHEN** se mantiene un clip arrastrado cerca del borde izquierdo o derecho
- **THEN** la vista se desplaza hacia ese lado y el destino del clip se actualiza

### Requirement: Aviso de enlace bloqueante
El editor SHALL explicar en la barra de operaciones cuando un enlace magnético impida mover un visual e indicar que se puede desactivar.
#### Scenario: Movimiento bloqueado
- **WHEN** se intenta mover una imagen o vídeo y los enlaces impiden el movimiento
- **THEN** se conserva el montaje y la barra indica cómo desactivar el enlace

### Requirement: Controles y estado de disolución
La barra SHALL ofrecer Dividir, Disolución y Añadir bloque mediante iconos con nombres accesibles y ayuda al pasar el puntero. Cada frontera visual contigua SHALL indicar su estado de disolución y permitir alternarlo.

#### Scenario: Controles de barra
- **WHEN** se pasa el puntero sobre uno de los tres iconos
- **THEN** se muestra el nombre de la acción y se conserva su disponibilidad según el proyecto

#### Scenario: Alternar frontera
- **WHEN** se pulsa el indicador de una frontera contigua o Disolución con el visual derecho seleccionado
- **THEN** cambia la preferencia de esa pareja y se informa del estado

#### Scenario: Sin frontera
- **WHEN** se pulsa Disolución sin un visual derecho válido ni el cursor en una frontera
- **THEN** se explica cómo seleccionar una frontera y no se modifica el montaje

### Requirement: Conexiones visibles entre pistas
El editor SHALL representar cada enlace de imagen y narración y de narración y subtítulos mediante una conexión distinguible entre sus clips. Los controles conservarán su función de activar o desactivar el enlace.
#### Scenario: Parejas y estados
- **WHEN** existen clips enlazables en las pistas fijas
- **THEN** cada conexión identifica sus extremos y distingue el estado desactivado
#### Scenario: Desplazar una pareja
- **WHEN** se mueve un clip durante la edición
- **THEN** la conexión sigue las posiciones de ambos extremos
