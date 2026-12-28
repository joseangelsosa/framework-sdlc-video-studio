# Vista previa fluida
## Alcance
Reproducción directa de imágenes, conservación de medios válidos al editar, anticipación de tres segundos y caché de conversiones ligeras. FFmpeg sigue exportando desde originales. Se propone un parche compatible.

## Decisión técnica
Se conserva la composición en el navegador para imágenes, fundidos y subtítulos. Se aplaza el renderizado de segmentos completos hasta contar con mediciones que justifiquen su coste. Las copias ligeras se solicitan ante incompatibilidad o vídeo superior a 1920 × 1080 y se almacenan en la sesión. La reproducción puede esperar si falta un recurso imprescindible.

## Verificación
La prueba sintética de tres imágenes de 1920 × 1080 tardó 0,543 s en la codificación anterior y 0,000090 s en consultar los archivos directamente. Esta comparación mide preparación, sin incluir decodificación ni reproducción del navegador. Se generó y reutilizó un vídeo de prueba a 960 × 540. La herramienta reproducible es tools/benchmark_preview.py.

Se actualizó la ayuda de timeline y export. El principal realizó la revisión funcional por discrepancia entre el perfil del revisor y la política del proyecto. El modelo efectivo no está verificado.

## Revisión de candidata
Huella 902a5fc973c8a61f6db4a6ff5b4d804bef6dbe2e9101c3cf98b119732e416d47. La suite completa superó 237 pruebas sin omisiones y OpenSpec estricto resultó correcto. La primera ejecución se invalidó porque la candidata cambió durante la comprobación. Se repitió sobre la candidata estable.

El transporte se probó con medios y reloj simulados en Node. Se verificaron la imagen directa, la reutilización, la sustitución de sesión, las respuestas tardías y la preparación de vídeo. El límite de dos conversiones simultáneas evita saturar el equipo. La revisión de ayuda confirmó los temas timeline y export. El principal realizó la revisión técnica y QA por la discrepancia del perfil del revisor.

## Prueba en escritorio
Ejecutar .venv/bin/python -m video_studio.ui. Abrir un montaje con imágenes, voz y vídeo. Mover el cursor, reproducir varios cortes y editar un subtítulo. Comprobar que los recursos permanecen disponibles y que un vídeo pesado puede usar su copia ligera. La latencia y los cortes en un navegador real quedan pendientes de la comprobación humana.

## Corrección tras prueba en macOS
La persona informó de saltos y del control multimedia de macOS. Se corrigió una espera indebida durante la optimización de vídeo. El visor usa Web Audio para programar voz y música con un reloj común, evitando un reproductor HTML independiente por bloque. El control del sistema puede seguir apareciendo según el navegador y macOS.

Candidata c60a2ba3e70b780e52af1cb994c4b639644fa0bf4165668eca17c87c6b6fbf47. Se superaron las pruebas automatizadas de mezcla, transporte y la suite completa, junto con OpenSpec. La prueba de fluidez en Safari/macOS sigue pendiente. Los dos ciclos de corrección están consumidos.

## Cierre 1.3.0
Aceptación explícita de la entrega tras probar imágenes y vídeo. Especificación archivada en `openspec/changes/archive/2026-12-28-mejora-vista-previa-fluida`.
