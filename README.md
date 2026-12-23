# Video Studio

Aplicación local para montar vídeos con pistas de imagen y audio, guiones y narraciones. Los materiales se guardan en la carpeta del proyecto.

## Requisitos

- Python 3.11 o posterior y NiceGUI 3.
- FFmpeg y FFprobe disponibles en el PATH o mediante sus rutas en la configuración de la interfaz. FFmpeg debe incluir libx264 y AAC.
- Para generar narraciones, el entorno de Kokoro ya preparado en `tts-evaluation`. La síntesis es opcional y utiliza sus recursos locales en modo offline.

Las dependencias se declaran en `pyproject.toml`. Su instalación requiere autorización específica del responsable del proyecto.

## Inicio

Con las dependencias disponibles, ejecutar desde la raíz del proyecto

```sh
.venv/bin/python -m video_studio.ui
```

Abrir la dirección local indicada en la terminal. La pantalla inicial permite crear un proyecto desde un ZIP. Para reabrir un proyecto, desplegar «Abrir o crear manualmente» e indicar su carpeta.

Si el puerto 8080 está ocupado, se puede elegir otro con `VIDEO_STUDIO_PORT=8765 .venv/bin/python -m video_studio.ui`.

## Flujo

1. Pulsa «Abrir ZIP» arriba a la izquierda. Selecciona el paquete con `AIDT_Video.json` y sus imágenes. «Ver prompt para mi IA» ofrece el contrato.
2. El montaje ocupa la pantalla. Las narraciones pendientes se generan al abrir el proyecto con la voz del proyecto. Puedes elegir idioma, voz y velocidad en «Voz del proyecto». El valor inicial detecta español o inglés.
3. Haz doble clic en un bloque para editar su guion y regenerar su audio. Usa Shift y clic para añadir clips a la selección. Mantén Shift y el botón del ratón y arrastra desde un hueco para dibujar un rectángulo. Arrastra un clip seleccionado o usa las flechas izquierda y derecha para mover toda la selección. Haz clic en un hueco para deseleccionar. Arrastra los bordes de un clip para recortarlo.
4. La línea bajo el cursor indica el tiempo. Al hacer clic se fija una marca de inicio que se guarda con el proyecto. Usa el zoom y el desplazamiento horizontal para recorrer el montaje.
5. El visor superior muestra la imagen seleccionada. «Generar vídeo de ejemplo» crea la vista previa con las mismas disoluciones que la exportación.
6. Pulsa «Exportar» arriba a la derecha y elige la resolución. Los resultados se guardan en `preview/` y `exports/`.

El símbolo de cadena en cada imagen enlaza su movimiento con la voz del bloque. Púlsalo para romper o recuperar el enlace. «Añadir música» muestra enlaces a recomendaciones de Pixabay. Descarga el archivo desde el navegador y arrástralo al modal o selecciónalo desde el equipo. El editor lo copia al proyecto. Los proyectos nuevos incluyen la pista 642002 de la carpeta media. Los controles de voz y música empiezan en 100% y 20%. La música se repite si hace falta y termina dentro de la duración del montaje.

El símbolo situado en la frontera entre bloques permite unirlos o separarlos. Al unirlos se acercan hasta tocarse. Al mover o ampliar un bloque, los vecinos que encuentra se desplazan en cadena. El movimiento se limita al llegar al inicio del montaje.

«Proyecto y ajustes» permite abrir proyectos manualmente y configurar las herramientas locales.

Los tiempos se guardan a 30 fotogramas por segundo. El vídeo usa H.264 y AAC y conserva las proporciones de las imágenes. Los proyectos anteriores se abren con sus tiempos iniciales derivados del audio. Al guardar la migración se conserva `project.v1.backup.json`.

El ZIP admite hasta 100 MiB, 250 MiB descomprimidos y 500 entradas. Cada imagen admite hasta 25 MiB. Si falta un archivo o el paquete no es válido, se informa del problema sin crear un proyecto. La opción manual permite importar un JSON y una carpeta con imágenes pendientes.

## Contrato de contenido

El JSON contiene bloques en orden de montaje. `id`, `script` e `image` son obligatorios. Los identificadores son alfanuméricos y únicos. `image` es un nombre de archivo PNG, JPEG o WebP en la carpeta de origen. `image_prompt` y `duration_seconds` son opcionales. La duración inicial es de cinco segundos si se omite. Al generar voz se ajustan los tiempos iniciales si no se han editado manualmente.

```json
{
  "version": 1,
  "title": "Mi vídeo",
  "blocks": [
    {
      "id": "B001",
      "script": "Texto del primer corte.",
      "image": "B001.png",
      "image_prompt": "Paisaje horizontal sin texto.",
      "duration_seconds": 5
    }
  ]
}
```

Si modificas manualmente los tiempos, revisa que la narración completa quepa en su elemento. Un recorte puede cortar palabras.

## Kokoro

En «Configuración local» indicar el intérprete Python del entorno existente. La ruta inicial es `~/Projects/tts-evaluation/.venv/bin/python`. El adaptador espera las cachés bajo `tts-evaluation/cache/` y no descarga modelos. La síntesis de bloques pendientes comienza al abrir el proyecto. Puedes regenerar un bloque desde su modal.

Las voces iniciales son Dora y Alex en español a velocidad 0.9, y las voces Heart, Michael, Emma y George en inglés a velocidad 1.0. La detección usa palabras frecuentes y elige español cuando el texto resulta ambiguo. Las preferencias manuales se guardan por bloque. Las voces españolas son preferencias provisionales y no garantizan acento peninsular. Los metadatos de síntesis se conservan en el proyecto. Si cambia un guion generado, hay que regenerar o importar otra narración antes de exportar.

## Comprobaciones

```sh
python3 -m unittest discover -s tests
openspec validate --all --strict --no-interactive
```

Las pruebas aisladas cubren persistencia, contratos, validación, construcción de comandos y la comunicación con Kokoro. La ejecución real del montaje y la interfaz requieren los programas y dependencias indicados.

Las imágenes contiguas se disuelven durante un máximo de medio segundo. Los huecos se mantienen negros.
