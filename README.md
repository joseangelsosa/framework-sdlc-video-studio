# Video Studio

Aplicación local para montar vídeos a partir de escenas ordenadas, imágenes, guiones y narraciones. Los materiales se guardan en la carpeta del proyecto.

## Requisitos

- Python 3.11 o posterior y NiceGUI 3.
- FFmpeg y FFprobe disponibles en el PATH o mediante sus rutas en la configuración de la interfaz. FFmpeg debe incluir libx264 y AAC.
- Para generar narraciones, el entorno de Kokoro ya preparado en `tts-evaluation`. La síntesis es opcional y utiliza sus recursos locales en modo offline.

Las dependencias se declaran en `pyproject.toml`. Su instalación requiere autorización específica del responsable del proyecto.

## Inicio

Con las dependencias disponibles, ejecutar desde la raíz del proyecto

```sh
python3 -m video_studio.ui
```

Abrir la dirección local indicada en la terminal. Crear un proyecto indicando su carpeta y título. Para reabrirlo, introducir la misma carpeta y pulsar «Abrir proyecto».

## Flujo

1. Añadir y ordenar escenas con las flechas. Escribir el guion e importar una imagen PNG, JPEG o WebP.
2. Importar audio WAV, MP3, M4A, FLAC u OGG, o generar narración con Kokoro.
3. Consultar el prompt de imagen y exportar el contrato JSON para preparar materiales externos. El contrato contiene los identificadores de escena, guiones y prompts.
4. Validar las entradas y exportar el MP4. El resultado se guarda como `video.mp4` dentro del proyecto. Para repetir la exportación, mover el archivo anterior.

El montaje conserva las proporciones de las imágenes con bandas cuando sea necesario. La salida usa 1920 × 1080, 30 fps, H.264 y AAC. La duración de cada escena se redondea hacia arriba al fotograma siguiente. Los archivos importados se copian a `assets/` y las referencias se guardan en `project.json`.

## Kokoro

En «Configuración local» indicar el intérprete Python del entorno existente. La ruta inicial es `~/Projects/tts-evaluation/.venv/bin/python`. El adaptador espera las cachés bajo `tts-evaluation/cache/` y no descarga modelos. La síntesis se ejecuta al pulsar «Generar audio».

Las voces iniciales son Dora y Alex en español a velocidad 0.9, y las voces Heart, Michael, Emma y George en inglés a velocidad 1.0. Las voces españolas son preferencias provisionales y no garantizan acento peninsular. Los metadatos de síntesis se conservan en el proyecto. Si cambia un guion generado, hay que regenerar o importar otra narración antes de exportar.

## Comprobaciones

```sh
python3 -m unittest discover -s tests
openspec validate --all --strict --no-interactive
```

Las pruebas aisladas cubren persistencia, contratos, validación, construcción de comandos y la comunicación con Kokoro. La ejecución real del montaje y la interfaz requieren los programas y dependencias indicados.
