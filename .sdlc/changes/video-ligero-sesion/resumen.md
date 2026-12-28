# Vídeo ligero para sesiones

## Resultado
El modal permite cargar una grabación y descargar un MP4 de hasta 720p y 15 fps. Conserva el original durante la sesión. Al montar el ZIP se puede reutilizar ese original o cargar otro de la misma grabación. Si se omite, se usa el vídeo del ZIP.

## Correspondencia
Se comprueba la duración con tolerancia de 0,25 segundos y la presencia de audio cuando se requiere. La persona debe aportar el mismo inicio y contenido temporal. La comparación de duración no acredita identidad.

## Verificación
La suite completa y OpenSpec estricto pasaron con el entorno virtual. Las pruebas generan vídeos con FFmpeg y comprueban la copia, los tiempos, el recurso original y el rechazo de duración incompatible. Se verificó la ayuda session-video. Una prueba de interfaz exigió cambiar el texto del botón a Montar sesión. Se usó un ciclo de corrección.

## Cierre 1.3.0
Aceptación explícita de la entrega tras probar imágenes y vídeo. Especificación archivada en `openspec/changes/archive/2026-12-28-video-ligero-sesion`.
