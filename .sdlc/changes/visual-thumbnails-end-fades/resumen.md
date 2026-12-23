# Miniaturas y fundidos
Revisión funcional completada. El usuario pospone los clips de vídeo y elige controles de color al inicio y final del proyecto. La duración de cada fundido se limita a 0,5 s y a la mitad del intervalo. Se continúa con la implementación.

## Candidata
`cebccda1455f2c43a7556c343b6451a77160e1b808e54f562f807d01a2044ec5`

Se añadieron miniaturas proporcionales con alternativa para archivos ausentes, controles independientes de inicio y final y persistencia con negro predeterminado. Ambos perfiles de render aplican fundidos de hasta medio segundo dentro del intervalo de salida.

## Comprobaciones y revisión
La suite unitaria y OpenSpec estricto finalizaron correctamente. Las pruebas incluyen píxeles de los extremos y duración mediante FFmpeg. La revisión de HTML y código cubrió los controles y las miniaturas. La interfaz queda pendiente de comprobación interactiva.

Se consumieron dos ciclos de corrección. El primero ajustó la medición de píxeles para excluir las bandas de imagen. El segundo difirió la importación de NiceGUI para conservar la prueba de arranque. La matriz QA y el control de revisión están listos.

## Aceptación
Pendiente de aceptación humana de esta candidata. No se realizaron commits ni publicación.

## Cierre de la versión estable
Decisión del responsable: vale, tenemos versión estable. Guarda todas las specs abiertas, y hagamos commit y push.

Candidata aceptada: `2abae69282ee2a2b6fa1ab22efdae0fa7c3afdce11e887fec7100d0872c7acca`

Archivo OpenSpec: `openspec/changes/archive/2026-12-23-visual-thumbnails-end-fades`. Comprobaciones actualizadas y control de aceptación correcto.
