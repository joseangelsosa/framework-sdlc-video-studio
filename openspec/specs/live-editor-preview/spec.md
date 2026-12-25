# live-editor-preview Specification

## Purpose
Permite revisar el montaje completo desde la línea de tiempo, antes de exportar. El visor muestra los visuales, los subtítulos y las disoluciones en la posición del cursor y reproduce las pistas de audio sincronizadas al avanzar.

## Requirements

### Requirement: Inspección y reproducción del montaje

El editor SHALL mostrar el contenido del montaje en la posición del cursor y permitir reproducir y pausar con Espacio en todo el editor cuando el foco no esté en un campo de edición ni en un control que use Espacio para su propia interacción. La reproducción SHALL usar todo el intervalo del montaje y comenzar sin depender de un MP4 completo. El cursor SHALL avanzar con la reproducción, mantenerse en la posición de pausa y detenerse al final del montaje.

#### Scenario: Inspeccionar antes, dentro y después de las marcas
- **WHEN** se sitúa el cursor antes, dentro o después de las marcas de exportación, sobre contenido del montaje
- **THEN** el visor muestra el fotograma y subtítulo correspondientes a esa posición

#### Scenario: Atravesar las marcas
- **WHEN** se pulsa Espacio antes de la marca inicial de un montaje que tiene clips después de la marca final
- **THEN** la reproducción comienza en el cursor, actualiza su posición y puede seguir hasta el final del montaje

#### Scenario: Pausa y reanudación
- **WHEN** se pulsa Espacio durante la reproducción y se vuelve a pulsar con el cursor en la misma posición
- **THEN** imagen, audio y cursor se pausan juntos y la reproducción se reanuda desde ese punto

#### Scenario: Edición de texto
- **WHEN** se pulsa Espacio con el foco en un campo que permite escribir
- **THEN** el campo recibe la pulsación y el visor conserva su estado

#### Scenario: Activar un control con el teclado
- **WHEN** se pulsa Espacio sobre un control que usa esa tecla para activarse
- **THEN** el control recibe la pulsación y el atajo de reproducción no se ejecuta

### Requirement: Composición sincronizada

La vista previa en vivo SHALL respetar los tiempos de fuente y posición de imágenes, vídeo, narración, audio de vídeo, música y subtítulos. SHALL aplicar ganancias, activación de pistas y clips, estilo de subtítulos y disoluciones entre visuales contiguos según los ajustes del proyecto. Las cortinillas de salida y el fundido final de música SHALL aplicarse solo al exportar.

#### Scenario: Montaje mixto
- **WHEN** el cursor recorre vídeo recortado mezclado con voz y música con subtítulos activos
- **THEN** se muestra el tramo fuente correspondiente, se oyen las pistas activas con su ganancia y se presenta el subtítulo de ese instante

#### Scenario: Hueco visual y audio corto
- **WHEN** se reproduce un tramo sin visual o sin muestras de voz
- **THEN** se muestra fondo negro donde falte visual y la voz queda en silencio donde falten muestras, manteniendo las otras pistas activas

#### Scenario: Disolución entre clips
- **WHEN** se cruza una frontera entre visuales contiguos
- **THEN** el visor aplica la disolución configurada o un corte directo según el estado de la frontera y conserva la duración del montaje

#### Scenario: Cruzar una marca con ajustes de salida
- **WHEN** se atraviesa en vivo una marca de exportación con cortinillas configuradas y música activa
- **THEN** los visuales y la música siguen según los ajustes de clips y pistas, sin aplicar la cortinilla ni el fundido final de exportación

#### Scenario: Edición del montaje
- **WHEN** se modifica un clip o ajuste que altera el contenido de la posición actual
- **THEN** el visor refleja el montaje actualizado al inspeccionar o reproducir esa posición

### Requirement: Carga y cambio de contenido

La vista previa en vivo SHALL indicar la espera o fallo de un recurso necesario en la posición actual y mantener disponible la navegación. La apertura de otro proyecto SHALL detener la reproducción anterior y descartar su contenido en el visor.

#### Scenario: Recurso ausente
- **WHEN** falla un recurso necesario para la posición actual
- **THEN** se informa del recurso no disponible y se puede buscar otra posición

#### Scenario: Buscar durante una carga
- **WHEN** se mueve el cursor mientras carga un recurso que solo se usa en la posición anterior
- **THEN** el resultado tardío no reemplaza el contenido correspondiente al cursor actual

#### Scenario: Abrir otro proyecto
- **WHEN** se abre otro proyecto durante la reproducción
- **THEN** se detienen sus medios anteriores y el visor queda preparado en la posición del cursor del nuevo proyecto
