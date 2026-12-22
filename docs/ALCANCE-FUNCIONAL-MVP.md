# Alcance funcional · Video Studio

## Orientación aprobada

Video Studio será una aplicación independiente para construir vídeos a partir de imágenes, guiones y narraciones. Las imágenes y los guiones se generan con herramientas externas siguiendo prompts y contratos definidos por la aplicación. El audio se importará inicialmente. El montaje será fundamentalmente determinista. No se integrará un LLM para generar contenidos. Kokoro TTS podrá evaluarse después como integración de esta aplicación.

Python, NiceGUI y FFmpeg fueron aprobados para el MVP. Kokoro se integra como herramienta local opcional de narración mediante el entorno existente en `tts-evaluation`.

## Primer MVP aprobado

1. Crear y guardar un proyecto con título y una lista ordenada de escenas.
2. Asociar a cada escena una imagen, su texto de guion y una narración importada o generada localmente con Kokoro.
3. Preparar prompts y contratos de intercambio para generar imágenes y guiones con herramientas externas. Permitir consultar o exportar esos materiales.
4. Validar entradas y comunicar archivos ausentes, formatos incompatibles y escenas incompletas.
5. Montar las escenas en el orden indicado usando la duración de cada narración. Exportar un vídeo local y mostrar el resultado o el error de exportación.
6. Reabrir el proyecto y conservar las referencias y el orden de las escenas.

## Escenarios de aceptación

- Dos escenas completas producen un vídeo en el mismo orden y con sus narraciones correspondientes.
- Una escena sin imagen o audio impide exportar y muestra qué falta.
- Reabrir un proyecto conserva las escenas y permite repetir el montaje con las mismas entradas y ajustes.
- Los prompts y contratos exportados identifican los campos requeridos para importar los contenidos externos.

## Decisiones aprobadas

- Primera interfaz local con NiceGUI y lógica de montaje en Python y FFmpeg.
- Salida inicial MP4, 1920 × 1080 y 30 fps, con vídeo H.264 y audio AAC.
- Ajustar imágenes al lienzo conservando proporciones y añadiendo bandas cuando sea necesario.
- Una narración por escena. La duración de la escena coincide con la del audio.

## Fuera del primer MVP

Generación interna con LLM, edición avanzada de audio, transiciones complejas, publicación remota y colaboración multiusuario. La síntesis se limita a la integración local opcional con Kokoro.
