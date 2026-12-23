# Cortinillas desde el track
Revisión funcional completada. El usuario eligió detección automática por posición. Una suelta sobre un bloque se coloca al terminar el último visual. Los huecos se rellenan hasta el siguiente visual y el final usa dos segundos.

## Candidata
`fbeab1336f540da4d860172f84a5bacbddf988baeafaf68fdde23c4214c5ee21`

Se añadió carga directa al track mediante arrastre o selector. Las cortinillas son imágenes independientes sin voz. El fin manual se amplía si hace falta para incluirlas.

## Verificaciones
85 pruebas superadas y OpenSpec estricto correcto. En el navegador se verificó la carga por selector y el historial. El arrastre desde el sistema operativo queda pendiente de prueba interactiva. JavaScript validado con Node.

Se consumieron dos ciclos de corrección. Se mantuvo el selector de archivos en el documento para permitir su uso en el navegador y se actualizó la prueba de controles del track.

## Aceptación
Pendiente de aceptación humana de esta candidata.

## Cierre de la versión estable
Decisión del responsable: vale, tenemos versión estable. Guarda todas las specs abiertas, y hagamos commit y push.

Candidata aceptada: `4501ca5e7e5bcec070e50b933f61bf2f6425ed68ba854d283b7d49e2c002383a`

Archivo OpenSpec: `openspec/changes/archive/2026-12-23-image-track-curtains`. Comprobaciones actualizadas y control de aceptación correcto.
