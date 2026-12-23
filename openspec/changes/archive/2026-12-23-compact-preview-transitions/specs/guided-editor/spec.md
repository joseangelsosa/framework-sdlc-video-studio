# Pantalla de montaje

## MODIFIED Requirements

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

## ADDED Requirements

### Requirement: Vista previa de imágenes
La aplicación SHALL mostrar la imagen del bloque seleccionado mientras no haya un vídeo de ejemplo actualizado y mostrar el vídeo generado cuando esté disponible.

#### Scenario: Imagen antes del vídeo
- **WHEN** se selecciona una imagen sin vista previa de vídeo actualizada
- **THEN** la vista previa muestra esa imagen
