# guided-editor Specification

## Purpose
Permite editar bloques y organizar sus pistas desde el editor de montaje.

## Requirements

### Requirement: Pasos visibles
La aplicación SHALL mostrar las pistas en una pantalla sin desplazamiento vertical, con título a la izquierda, vista previa a la derecha y desplazamiento horizontal de la línea de tiempo.

#### Scenario: Proyecto recién importado
- **WHEN** se abre un proyecto
- **THEN** el título, la vista previa y las pistas están visibles en la pantalla principal

#### Scenario: Exportar
- **WHEN** se pulsa Exportar
- **THEN** se ofrecen la resolución y la exportación del proyecto activo

### Requirement: Información del bloque
La aplicación SHALL abrir un modal al seleccionar un bloque para editar el guion, ajustar la voz y regenerar el audio.

#### Scenario: Selección de bloque
- **WHEN** se selecciona un bloque
- **THEN** sus datos y acciones aparecen juntos en el modal

### Requirement: Escala temporal y audio visible
La aplicación SHALL permitir ampliar y reducir la escala de la línea de tiempo sin modificar los tiempos guardados y mostrar clips de audio solo cuando exista audio asociado.

#### Scenario: Reducir escala
- **WHEN** el usuario reduce el zoom
- **THEN** las barras ocupan menos espacio y conservan sus tiempos

#### Scenario: Audio pendiente
- **WHEN** un bloque carece de audio
- **THEN** su barra de audio no se muestra

### Requirement: Edición en el montaje
La aplicación SHALL permitir editar el guion y generar la narración del bloque seleccionado junto a las pistas.

#### Scenario: Editar un bloque
- **WHEN** se selecciona un bloque y se modifica su guion
- **THEN** las pistas permanecen visibles y el texto se guarda en el bloque

#### Scenario: Sin proyecto
- **WHEN** se abre la aplicación sin proyecto
- **THEN** se muestra el espacio de montaje vacío con la opción de abrir ZIP

### Requirement: Vista previa de imágenes
La aplicación SHALL mostrar la imagen del bloque seleccionado mientras no haya un vídeo de ejemplo actualizado y mostrar el vídeo generado cuando esté disponible.

#### Scenario: Imagen antes del vídeo
- **WHEN** se selecciona una imagen sin vista previa de vídeo actualizada
- **THEN** la vista previa muestra esa imagen

### Requirement: Selección múltiple de clips
La aplicación SHALL permitir añadir clips con Shift y clic y seleccionar por intersección al mantener Shift y arrastrar desde un hueco.

#### Scenario: Selección acumulada
- **WHEN** se pulsa Shift y se hace clic en otro clip
- **THEN** ambos clips quedan seleccionados

#### Scenario: Selección rectangular
- **WHEN** se mantiene Shift y el botón del ratón y se arrastra desde un hueco
- **THEN** el rectángulo añade los clips que intersecta y la selección permanece al soltar

#### Scenario: Limpiar selección
- **WHEN** se hace clic sin Shift en un hueco
- **THEN** se elimina la selección

### Requirement: Movimiento conjunto
La aplicación SHALL desplazar los clips seleccionados con el ratón o las flechas y conservar las distancias relativas.

#### Scenario: Movimiento válido
- **WHEN** se arrastra un clip seleccionado o se pulsa una flecha con el timeline enfocado
- **THEN** todos los clips seleccionados se desplazan el mismo número de fotogramas

#### Scenario: Movimiento inválido
- **WHEN** el desplazamiento produce tiempos negativos o solapamientos en una pista
- **THEN** se conservan los tiempos anteriores de todos los clips

### Requirement: Marca de inicio
La aplicación SHALL mostrar una línea vertical bajo el cursor y fijar una marca temporal al hacer clic en el timeline.

#### Scenario: Fijar y recuperar la marca
- **WHEN** se hace clic en una posición temporal y se reabre el proyecto
- **THEN** la marca aparece en el fotograma guardado sin iniciar la reproducción

### Requirement: Enlace magnético
La aplicación SHALL enlazar inicialmente la imagen y la voz de cada bloque y mostrar un símbolo que permita cambiar el enlace.

#### Scenario: Mover un clip enlazado
- **WHEN** se mueve la imagen o la voz de un bloque enlazado
- **THEN** ambos clips se desplazan la misma cantidad sin exigir seleccionarlos juntos

#### Scenario: Romper y recuperar el enlace
- **WHEN** se pulsa el símbolo de enlace
- **THEN** el bloque alterna entre movimiento independiente y conjunto y conserva el estado al reabrir

#### Scenario: Movimiento incompatible
- **WHEN** el movimiento enlazado produce un solapamiento
- **THEN** se conservan las posiciones anteriores de ambos clips

### Requirement: Selección de música
La aplicación SHALL mostrar una tercera pista de música y permitir escuchar muestras de 20 segundos de opciones de Pixabay antes de descargar la elegida.

#### Scenario: Elegir música
- **WHEN** se escucha una muestra y se confirma una opción
- **THEN** se descarga el original al proyecto y aparece en la pista de música con su procedencia

#### Scenario: Descarga fallida
- **WHEN** Pixabay no responde o el archivo no contiene audio válido
- **THEN** se informa del error y se conserva la música anterior

### Requirement: Volúmenes independientes
La aplicación SHALL ofrecer controles de volumen para voz y música con valores iniciales de 100% y 20% respectivamente.

#### Scenario: Guardar niveles
- **WHEN** se cambian los niveles y se reabre el proyecto
- **THEN** se recuperan los valores guardados
