# Controles de subtítulos

## Comportamiento

La pista empieza desactivada. El icono de ojo controla su inclusión en vista previa y exportación. Los proyectos anteriores conservan sus frases y empiezan con la inclusión desactivada.

El modal permite reducir y ampliar la letra, elegir blanco o negro y ajustar la opacidad del fondo de color opuesto. La muestra mantiene 16:9 y permanece disponible con la pista apagada.

## Verificación

103 pruebas superadas y OpenSpec validado en modo estricto. Las pruebas cubren preferencias, migración, valores inválidos, color, opacidad, tamaño y render con la pista activada y desactivada.

Safari permitió comprobar los botones, el cambio de color, la opacidad, el guardado, la activación y la generación de vista previa y MP4. Se inspeccionó un fotograma exportado con texto negro y fondo al 50%.

## Corrección

La muestra se comprimía verticalmente en el modal. Se corrigió su tamaño flexible y se comprobó la proporción en Safari. Se consumió un ciclo de corrección.

## Revisión

Candidata d30b587a92abc84988c06af9a73fc044446e832e3f3002f8390ce849fb3c2cfc. Control de revisión listo. Aceptado por el responsable.

## Cierre
Decisión «vale, funciona perfecto. guardemos todo, commit y push de esta versión». Candidata aceptada 60ee4e71e6863b7b2ef7a0f69772da53c1f217a5cf32c4f832d5ef7d69fde998. Archivo openspec/changes/archive/2026-12-23-subtitle-track-controls.
