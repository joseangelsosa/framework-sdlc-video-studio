# Distribución del editor

## Alcance e hito
Marco 16:9 centrado, controles de salida bajo la vista previa, tema oscuro inicial y marcas automáticas.

## Decisiones
Las seis respuestas de refinamiento constan en refinement.json. El responsable aprobó la ficha con «sí». El marco mínimo es 1100 × 618,75 píxeles. En ventanas menores se desplaza la aplicación. La primera edición manual congela ambas marcas.

El responsable indicó incluir la música en el intervalo automático junto con imagen y voz.

## Correcciones
1 ciclo consumido para adaptar la prueba de huecos al nuevo intervalo automático. Referencia en corrections/01.json.

## Candidata y comprobaciones
Candidata 87f293ae52ff2061f096de28df28b069d9d826916f3ad9b706cdb4d1d437a7c5.

69 pruebas superadas sin omisiones. OpenSpec validó todos los cambios y especificaciones en modo estricto. FFmpeg verificó la duración de vista previa y exportación. Las pruebas incluyen música antes y después de los bloques y marcas manuales. La revisión anterior comprobó el editor y el cambio de tema en navegador.

## Aceptación
El responsable aceptó la candidata 87f293ae52ff2061f096de28df28b069d9d826916f3ad9b706cdb4d1d437a7c5 con «perfecto. Guarda, commit y push para abrir otro cambio.»

Archivo OpenSpec en openspec/changes/archive/2026-12-23-editor-workspace-layout/.
