# Progreso de operaciones

## Alcance

Estado persistente en la franja inferior. Progreso de montaje y codificación mediante FFmpeg, segmentos de Kokoro y bloques terminados. Las operaciones sin medida muestran actividad indeterminada. Se mantiene el resultado o error hasta el siguiente aviso.

## Nombres

Se usa el título saneado y la fecha y hora locales al iniciar la exportación. La reserva exclusiva añade un contador ante coincidencias.

## Verificación

La suite ejecutó 95 pruebas sin omisiones. Incluye montaje real de vista previa y exportación con avances, errores de FFmpeg, creación del panel y reservas concurrentes. OpenSpec validó los requisitos en modo estricto. La construcción del editor con NiceGUI se comprobó en memoria.

En una segunda ejecución se abrió el servidor local con permisos de ejecución ampliados. Safari mostró el porcentaje durante la vista previa y la exportación, los mensajes finales y la regeneración real de Kokoro. Se verificaron el MP4 exportado y el audio registrado en el proyecto de prueba aislado. El servidor de prueba se detuvo al terminar.

## Correcciones

Se reservó un ciclo para corregir un paréntesis en la prueba de integración. Las comprobaciones posteriores finalizaron correctamente.

## Revisión

Candidata b2d73bee082852b5d26d3f0a2aeb3e6ee069ad942d444ca43adb91459728142a. Matriz y revisión registradas. Aceptado por el responsable.

## Cierre
Decisión «vale, funciona perfecto. guardemos todo, commit y push de esta versión». Candidata aceptada b4de44f2baf31670c73af76db8c2a3830dbcf775bb12c8c718b29bf82e2a4949. Archivo openspec/changes/archive/2026-12-23-operation-progress.
