# Distribución del editor

## Alcance e hito
Marco 16:9 centrado, controles de salida bajo la vista previa, tema oscuro inicial y marcas automáticas.

## Decisiones
Las seis respuestas de refinamiento constan en refinement.json. El responsable aprobó la ficha con «sí». El marco mínimo es 1100 × 618,75 píxeles. En ventanas menores se desplaza la aplicación. La primera edición manual congela ambas marcas.

## Correcciones
1 ciclo consumido para adaptar la prueba de huecos al nuevo intervalo automático. Referencia en corrections/01.json.

## Candidata y comprobaciones
Candidata d0fdb13502bf9296909dfde2088764ca66dc5f193ccfe4007f6cdd52d6845720.

53 pruebas superadas sin omisiones. OpenSpec validó todos los cambios y especificaciones en modo estricto. FFmpeg verificó la duración de vista previa y exportación. Se comprobó en navegador el editor con un proyecto temporal y el cambio de tema. El desplazamiento en ventanas pequeñas se verificó por las reglas CSS.

## Aceptación
Pendiente de aceptación de esta candidata. No se realizaron commits ni publicación.
