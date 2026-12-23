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
