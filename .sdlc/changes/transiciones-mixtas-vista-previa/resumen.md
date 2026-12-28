# Transiciones mixtas en vista previa

## Alcance
Se prepara el audio del vídeo por intervalo en PCM y se respeta el desplazamiento al programarlo. El visor dispone de respaldo por búsqueda de fotogramas si Safari rechaza reproducir vídeo silenciado. Los errores de audio de vídeo se identifican y los fallos de preparación se registran.

## Investigación y pruebas
Se localizó una copia del proyecto afectado y se verificó que sus archivos existen. Una reproducción de la copia anterior al cambio atravesó el primer corte en Safari, por lo que no se pudo atribuir con certeza el fallo original a una causa única. Tras el cambio se comprobaron en Safari los cortes a vídeo con audio, vuelta a imagen y vídeo con narración sin audio original. Las pruebas automatizadas cubren recorte PCM real, caché, planificación y rechazo de reproducción.

## Estado
Suite completa y OpenSpec correctos. Huella b3e22a86c1f21ab26a68c56933ed1abb726dc18a204d49e2022f9f5561f3892f. Pendiente aceptación humana. Reinicia Video Studio para cargar los cambios locales.

## Cierre 1.3.0
Aceptación explícita de la entrega tras probar imágenes y vídeo. Especificación archivada en `openspec/changes/archive/2026-12-28-transiciones-mixtas-vista-previa`.
