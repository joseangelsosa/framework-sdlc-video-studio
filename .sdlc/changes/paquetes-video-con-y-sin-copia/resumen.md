# Paquetes de vídeo con y sin copia

## Alcance
La opción previa a la subida permite omitir la compresión y validar el vídeo recibido. El contenedor incluye dos ZIP independientes con y sin vídeo. Cada versión se puede generar directamente desde el editor. La versión sin vídeo conserva el identificador de la sesión y solicita reutilizar el vídeo compartido en la misma conversación.

## Verificación
Se comprobó en el editor local la omisión de compresión y la descarga de la versión sin vídeo. Las pruebas verifican ambos modos de preparación, los contenidos de los ZIP y los adjuntos. La versión sin vídeo se genera sin leer ni empaquetar el vídeo.

## Límites
La IA necesita conservar acceso al vídeo en la conversación. Si lo pierde, habrá que adjuntarlo otra vez. Al omitir la compresión, el archivo subido se usa también para editar, con la calidad y el tamaño que tenga.

## Estado
Suite completa y OpenSpec correctos. Huella 0da77c3fca8aa81a850405e608929fb3ddb8f200673cdbf6abbe01114da045e7. Pendiente aceptación humana.

## Cierre 1.3.0
Aceptación explícita de la entrega tras probar imágenes y vídeo. Especificación archivada en `openspec/changes/archive/2026-12-28-paquetes-video-con-y-sin-copia`.
