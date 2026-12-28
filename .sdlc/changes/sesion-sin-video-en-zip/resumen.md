# Sesión sin vídeo en el ZIP

## Resultado
El modal conserva el original, prepara una copia ligera y ofrece copiar el prompt y descargar la copia. La persona entrega ambos a su IA. El modal sigue abierto después del montaje.

## Contrato
La versión 2 contiene session.json y las dos cortinillas. El identificador y la duración vinculan el ZIP a la preparación. El importador copia el original al proyecto y utiliza sus tiempos. La versión 1 sigue disponible para integraciones anteriores.

## Simulación
Se generó una grabación con FFmpeg, se preparó su copia y se simuló la respuesta de IA con dos fragmentos. Se comprobó que el proyecto usa el original y alterna audio original y narración. Se rechazaron respuestas de otra sesión, sin original, con duración distinta y con vídeo adicional.

## Verificación
La suite completa y OpenSpec estricto pasaron. La ayuda session-video se comprobó. No se conectó un proveedor de IA externo.

## Cierre 1.3.0
Aceptación explícita de la entrega tras probar imágenes y vídeo. Especificación archivada en `openspec/changes/archive/2026-12-28-sesion-sin-video-en-zip`.
