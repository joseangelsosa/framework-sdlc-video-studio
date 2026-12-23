# Música inicial e historial

## Alcance e hito

El responsable aprobó con «sí» la propuesta funcional presentada en la conversación para implementar música inicial, borrado independiente, historial de diez acciones y distribución de pistas.

## Decisiones

Tras el bloqueo de Pixabay, el responsable aprobó con «sí» usar enlaces y carga local. El MP3 aportado se incorporó a media y se copia a assets/music al crear proyectos. Los proyectos existentes conservan su música. Los archivos multimedia se mantienen al borrar clips para permitir deshacer. El historial vive durante la sesión.

El responsable aprobó con «sí» los iconos y las descripciones del historial. El catálogo central genera su documentación y las instrucciones del proyecto exigen mantenerlo al cambiar acciones.

El responsable indicó incluir la música en los límites automáticos del vídeo. Las marcas manuales conservan sus valores.

## Correcciones

1 ciclo consumido para aislar la prueba de música pendiente. Referencia en corrections/01.json.

## Candidata y comprobaciones

Candidata 87f293ae52ff2061f096de28df28b069d9d826916f3ad9b706cdb4d1d437a7c5.

69 pruebas superadas sin omisiones y OpenSpec estricto correcto. Se verificaron música antes y después de los bloques y límites manuales. La matriz y la revisión constan en qa-coverage.json y review.json. En navegador se comprobaron las entradas Añadir y Guion con iconos y letra de 11 píxeles. La importación local del MP3 también se verificó en la candidata anterior.

## Aceptación

El responsable aceptó la candidata 87f293ae52ff2061f096de28df28b069d9d826916f3ad9b706cdb4d1d437a7c5 con «perfecto. Guarda, commit y push para abrir otro cambio.»

Archivo OpenSpec en openspec/changes/archive/2026-12-23-editor-history-default-music/.
