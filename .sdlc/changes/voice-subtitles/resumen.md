# Subtítulos de voz

## Decisiones

El responsable eligió frases con tiempos estimados y editables, texto integrado y fondo semitransparente sobre la imagen.

## Resultado

La pista deriva de la voz y sigue sus movimientos y recortes. El diálogo permite editar frases y tiempos, activar subtítulos, ajustar el tamaño y ver una muestra sobre la imagen del instante elegido. La vista previa y la exportación comparten la capa de texto.

La capa utiliza CoreText y CoreGraphics de macOS. Los tiempos se estiman por longitud de texto y duración del audio. Cambiar el guion o reemplazar la narración vuelve a estimar las frases.

## Comprobaciones

100 pruebas superadas y OpenSpec validado en modo estricto. Se comprobó el render real de vista previa y exportación con FFmpeg. Safari permitió verificar la pista, el ajuste de tamaño, la edición de texto y la generación de ambos vídeos. Se inspeccionó un fotograma del MP4 exportado. El servidor de prueba se detuvo.

## Correcciones

Se consumieron dos ciclos para actualizar la prueba de controles y corregir las dimensiones esperadas en la prueba de exportación. La suite final superó ambas comprobaciones.

## Revisión

Candidata 2e9bdb10e8825be6f90c2be8c7b228cd963f3db506f782ddbc375ea9cedf96d4. Control de revisión listo. Aceptado por el responsable.

## Cierre
Decisión «vale, funciona perfecto. guardemos todo, commit y push de esta versión». Candidata aceptada 2930574debf38bc45a42a1b5a5072a6bd96574f6aece68fd1eeb5bea8a2f1077. Archivo openspec/changes/archive/2026-12-23-voice-subtitles.
