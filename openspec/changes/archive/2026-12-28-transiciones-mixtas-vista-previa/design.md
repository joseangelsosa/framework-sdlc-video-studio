# Diseño
El audio de vídeo se prepara por intervalo de clip en PCM compatible y se sincroniza desde el inicio de ese intervalo. El caché distingue origen, recorte y versión de formato. Los vídeos silenciosos no solicitan audio.

El visor distingue espera, error de vídeo y error de audio. Un rechazo de reproducción automática puede usar búsqueda de fotogramas como respaldo para el vídeo silenciado. Las respuestas obsoletas se descartan y las cargas activas mantienen su identidad durante la reproducción.

## Patrones de diseño
Separar preparación de medios, reloj de audio y composición. Probar cruces entre tipos, recortes y errores con medios reales y transporte simulado.
