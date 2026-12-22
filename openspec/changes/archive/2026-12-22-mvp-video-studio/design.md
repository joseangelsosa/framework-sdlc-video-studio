# Diseño

## Arquitectura

La interfaz NiceGUI llama a servicios Python independientes para proyectos, intercambio, validación, montaje y narración. Un proyecto JSON versionado conserva escenas con identificadores estables y rutas relativas a su carpeta cuando sea posible. Las escrituras se hacen de forma atómica.

## Montaje

FFprobe inspecciona el audio y FFmpeg genera segmentos con imagen ajustada al lienzo, audio AAC y vídeo H.264. Se concatenan en orden tras normalizar parámetros. La duración se cuantiza al fotograma y se comunica cualquier error. El resultado se publica mediante renombrado al terminar. Los temporales se eliminan al finalizar.

## Narración

Un proceso separado ejecuta un adaptador de Video Studio con el intérprete configurable de `tts-evaluation/.venv`. El adaptador usa Kokoro y sus cachés existentes en modo offline, sin modificar ese proyecto. El usuario configura la ruta local y solicita la síntesis explícitamente. Se conservarán el WAV y los metadatos de síntesis en el proyecto.

Las preferencias iniciales son español ef_dora y em_alex a 0.9, inglés US af_heart y am_michael e inglés UK bf_emma y bm_george a 1.0. No se garantiza acento peninsular. Los textos largos se segmentan conservando el orden y las pausas. Los errores y avisos se muestran sin sustituir el audio anterior.

## Riesgos

- Las dependencias y los recursos locales pueden faltar. La interfaz informa del requisito y permite importar audio.
- La síntesis y el montaje pueden tardar. Se ejecutan fuera del bucle de interfaz y se muestran sus estados.
- Las rutas externas pueden dejar de existir. Se validan antes de exportar.
- La salida puede diferir entre versiones de FFmpeg. Se registran versión y ajustes para repetir el montaje.

## Entorno

Las dependencias de Video Studio se declararán en el proyecto. Su instalación y cualquier modificación del entorno externo requieren instrucciones específicas.
