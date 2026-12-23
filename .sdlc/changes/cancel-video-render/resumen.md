# Cancelar vista previa y exportación

## Decisión funcional
El responsable solicita poder detener un render desde la barra de operaciones y pregunta por el soporte de las librerías. FFmpeg y FFprobe se ejecutan como procesos hijos; se puede detener el proceso perteneciente al render mediante `subprocess.Popen`. NiceGUI mantiene el hilo ocupado hasta completar la limpieza sin matar el hilo de Python. Las fases Python comprueban la cancelación en puntos de trabajo discretos, incluyendo la preparación de las frases de subtítulos.

## Implementación
`RenderCancellation` coordina cada operación, registra el proceso activo, acepta solicitudes repetidas de manera segura y sincroniza cancelación y publicación del MP4. `render_timeline` y sus procesos de preparación y codificación comprueban el control; la carpeta temporal contiene resultados intermedios. `ui.py` muestra el botón solo durante vista previa y exportación; la barra indica cancelación, deja de consumir avances y oculta el botón tras limpiar. Las reservas exclusivas de exportaciones canceladas se eliminan, el montaje y la vista previa anterior se conservan. Se conserva el comportamiento de otras operaciones. La aceptación de los cambios de subtítulos y ajuste magnético se registró y su OpenSpec se archivó antes de este cambio.

## Verificaciones
- 159 pruebas ejecutadas y superadas; 19 elementos de OpenSpec validados en modo estricto.
- `test_cancel_render.py` cubre proceso real FFmpeg, proceso sin progreso, registro tardío, cancelación previa, preparación de subtítulos, exclusión mutua de publicación y cancelación, render real cancelado y reintento en ambos modos.
- `test_cancel_render_ui.py` ejecuta la interfaz de NiceGUI con render simulado y comprueba el botón, la cancelación de vista previa y exportación, conservación de previos, eliminación de reserva y nuevo intento.
- El tema `export` de ayuda se actualizó y superó la comprobación respecto a la referencia previa, y se regeneró y comprobó el catálogo de controles. No se necesitaron ciclos de corrección.

## Candidata
`396e8ae186814b38d581848049c2be6afa166a2c7426ffb53c5361c8192751f6`

Pendiente de aceptación del responsable antes de archivar y publicar la versión 1.0.

## Revalidación con los últimos ajustes 1.0
La regeneración de voz y el autoplay se implementan en `autoplay-project-voice`. La candidata conjunta `6c984aae61b1955fed3eb18d630b18b5b05515beb69ec84fa2f9dbbec53d3d11` se revalidó para la cancelación, con la prueba de que no se sustituye el reproductor anterior tras cancelar. Se mantienen los cuatro escenarios y la matriz QA existente.

## Cierre de la versión 1.0.0
El responsable acepta la candidata `c02d235ed5cd7f6858b63fa0fe4eafda2cc750a62697c481b9ba5525cad4e0fe` con la expresión «ahora sí estamos en la versión 1.0.0. Guarda, commit, push y prepara las etiquetas para marcar como 1.0.0». Se verificó la aceptación con el gate SDLC y se archivó OpenSpec en `openspec/changes/archive/2026-12-23-cancel-video-render/`.
