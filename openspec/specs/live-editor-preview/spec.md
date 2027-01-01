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

### Requirement: Reproducción de vídeo en el visor
El visor SHALL servir vídeos y audio mediante transporte compatible con rangos y mostrar el vídeo directamente en el área de vista previa. SHALL intentar una copia compatible cuando falle un medio y comunicar la espera o el fallo.

#### Scenario: Vídeo recortado
- **WHEN** se inspecciona o reproduce un vídeo desde un desplazamiento de fuente
- **THEN** el visor muestra el fotograma correspondiente y permite continuar la reproducción

#### Scenario: Vídeo incompatible
- **WHEN** el navegador no puede cargar o reproducir el vídeo original
- **THEN** el visor solicita una copia compatible una sola vez y muestra la espera o el fallo

### Requirement: Reutilización de recursos del visor
El visor SHALL conservar los recursos válidos al actualizar el montaje de la misma sesión y preparar los próximos tramos sin esperar un vídeo completo.

#### Scenario: Edición sin cambiar recursos
- **WHEN** se modifica una posición o un subtítulo
- **THEN** el visor reutiliza los medios que mantienen su identidad y refleja el plan actualizado

#### Scenario: Cambio de sesión
- **WHEN** se abre otro proyecto o llega una preparación de la sesión anterior
- **THEN** se liberan los medios anteriores y se ignoran los resultados obsoletos

### Requirement: Volumen maestro de vista previa
El visor SHALL ofrecer un volumen maestro independiente de las pistas y la exportación y mostrar el nivel de la mezcla cuando esté disponible.

#### Scenario: Ajuste de volumen
- **WHEN** la persona cambia el volumen durante la reproducción
- **THEN** la mezcla cambia inmediatamente y el medidor refleja la señal resultante

#### Scenario: Medidor no disponible
- **WHEN** el navegador carece de análisis de audio
- **THEN** el visor permite ajustar el volumen compatible e indica que el medidor no está disponible

### Requirement: Detención desde el botón principal
El visor SHALL alternar el botón principal entre reproducir y detener.

#### Scenario: Detener y reanudar
- **WHEN** la persona pulsa Stop durante la reproducción
- **THEN** se detienen las fuentes y el cursor se conserva para reanudar

### Requirement: Reproducción mixta sincronizada y recuperable
El visor SHALL sincronizar las pistas activas con el reloj de audio y recuperar búsquedas de vídeo bloqueadas con una copia del intervalo utilizado.

#### Scenario: Transición de vídeo con audio a narración
- **WHEN** la reproducción cruza una frontera entre vídeo con audio y vídeo con narración
- **THEN** el visor continúa con las pistas activas y sus ganancias sin duplicar audio

#### Scenario: Búsqueda bloqueada
- **WHEN** un vídeo no termina de buscar su posición de origen
- **THEN** el visor intenta una copia ligera del intervalo y comunica un fallo si tampoco puede prepararla

#### Scenario: Audio no disponible
- **WHEN** el navegador rechaza iniciar el audio o un recurso no se puede preparar
- **THEN** el visor comunica el problema y permite reintentar o navegar

### Requirement: Transiciones con audio de vídeo
El visor SHALL atravesar imágenes y vídeos con audio activado o desactivado sin detenerse por la preparación de un recurso disponible. El audio de vídeo SHALL respetar el recorte de fuente y el volumen.

#### Scenario: Imagen a vídeo con audio
- **WHEN** la reproducción pasa de una imagen a un vídeo con audio activo y recortado
- **THEN** el visor muestra el vídeo y reproduce el intervalo de audio correspondiente sin duplicarlo

#### Scenario: Vídeo sin audio a imagen
- **WHEN** un vídeo tiene el audio desactivado o carece de pista y le sigue una imagen
- **THEN** el visor continúa con las demás pistas activas sin solicitar audio inexistente

#### Scenario: Error durante una transición
- **WHEN** falla un recurso necesario o el navegador rechaza reproducir vídeo silenciado
- **THEN** el visor intenta una recuperación compatible o identifica el recurso afectado y permite navegar

### Requirement: Salida nativa en Safari
El visor SHALL reproducir las pistas mediante elementos de audio nativos en Safari sin duplicar la salida Web Audio.
#### Scenario: Reproducción mixta
- **WHEN** se reproduce voz, música y audio de vídeo
- **THEN** cada pista activa conserva su volumen y posición
#### Scenario: Bloqueo del navegador
- **WHEN** Safari impide iniciar el audio nativo
- **THEN** el visor informa del fallo y permite reintentar
#### Scenario: Detención
- **WHEN** se detiene o se busca otra posición
- **THEN** se detienen los elementos anteriores y se conserva la posición elegida

### Requirement: Continuidad del audio nativo
El visor SHALL mantener las pistas nativas activas sin buscar ni pausar repetidamente durante la reproducción.
#### Scenario: Imágenes y narración
- **WHEN** se reproduce un montaje de imágenes con narración y música
- **THEN** los retrasos del elemento de audio no provocan búsquedas ni pausas repetidas
#### Scenario: Búsqueda y reanudación
- **WHEN** se busca otra posición o se reanuda después de detener
- **THEN** las pistas se posicionan antes de continuar
#### Scenario: Bloqueo de salida
- **WHEN** Safari rechaza el inicio de una pista
- **THEN** el visor informa del fallo y permite reintentar

### Requirement: Silencio de pistas ocultas
La vista previa SHALL silenciar las pistas de narración, música y audio de vídeo cuando estén ocultas y restaurar su sonido al mostrarlas si están activadas.
#### Scenario: Ocultar durante la reproducción
- **WHEN** se oculta una pista de audio durante la reproducción
- **THEN** deja de sonar sin afectar a las demás pistas
#### Scenario: Mostrar una pista
- **WHEN** se muestra una pista oculta
- **THEN** vuelve a sonar desde la posición actual si está activada y conserva su volumen
#### Scenario: Carga pendiente
- **WHEN** se oculta una pista mientras se prepara su audio
- **THEN** la carga no inicia sonido para la pista oculta
#### Scenario: Pista desactivada
- **WHEN** se muestra una pista desactivada
- **THEN** permanece en silencio
