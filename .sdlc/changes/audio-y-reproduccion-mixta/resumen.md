# Audio y reproducción mixta

El visor usa el reloj de Web Audio, programa las pistas activas y anticipa búsquedas de vídeo. Una búsqueda bloqueada solicita una copia ligera del intervalo usado. Se acotan las esperas y se informa de los fallos.

Se comprobó en Safari una copia del proyecto afectado. El mezclador produjo señal antes y después de la transición a narración y el cursor avanzó. No se pudo verificar la salida física del Mac desde la sesión.

Pruebas de transporte, reloj, mezcla y recorte real con FFmpeg. Ayuda actualizada en Montaje y Vista previa. Pendiente completar comprobaciones y aceptación humana.

253 pruebas superadas y OpenSpec válido. Huella 93c42588f4200da8b61065f04f45054e009092a17cdaeb1422d0847c1f810835. Reiniciar Video Studio para cargar la corrección local. Pendiente aceptación humana.

## Cierre 1.3.0
Aceptación explícita de la entrega tras probar imágenes y vídeo. Especificación archivada en `openspec/changes/archive/2026-12-28-audio-y-reproduccion-mixta`.
