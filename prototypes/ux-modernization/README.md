# Prototipo de espacio de edición

Interfaz aislada para validar la distribución y los gestos antes de integrar Video Studio. Usa HTML, CSS y JavaScript locales. No abre ni guarda proyectos reales y no ejecuta FFmpeg ni Kokoro.

## Abrir

Desde la raíz del proyecto

    python3 -B -m http.server 8765 --bind 127.0.0.1 --directory prototypes/ux-modernization

Abrir http://127.0.0.1:8765 en el navegador. Si el puerto está ocupado, elegir otro. Detener el servidor con Ctrl+C.

## Recorrido de validación

1. Ajustar los separadores laterales y el separador horizontal. Plegar recursos y cambiar el tema.
2. Buscar un recurso, seleccionarlo y añadirlo al montaje.
3. Seleccionar un clip. Arrastrarlo a un hueco, o arrastrar su borde para recortar. Los clips vinculados acompañan el gesto. Una guía señala el ajuste a una frontera próxima.
4. Cambiar inicio y duración desde el inspector. Probar vincular, dividir, deshacer y rehacer. El menú contextual ofrece acciones rápidas.
5. Cambiar el zoom, desplazarse horizontalmente y pulsar la regla para mover el cursor. Reproducir y pausar. Marcar inicio y fin con I y O.
6. Abrir Nuevo y Proyecto y usar los botones visibles de la cabecera. Revisar las acciones de las cinco pistas y los diálogos de configuración. El inventario está en [CONTROL-COVERAGE.md](CONTROL-COVERAGE.md).
7. Reducir la ventana y comprobar el acceso a los paneles. Exportar abre la configuración y una simulación del progreso que puede cancelarse.

Espacio controla el transporte, S divide, las flechas desplazan la selección un fotograma y Supr elimina. Ctrl o Cmd con Z deshace y con Y rehace. Shift y clic permiten seleccionar varios clips.

## Verificación del navegador

Con el servidor iniciado y Playwright disponible en el entorno, ejecutar

    node prototypes/ux-modernization/verify.cjs

Se admiten `PLAYWRIGHT_MODULE`, `CHROME_EXECUTABLE` y `PROTOTYPE_URL` para indicar una instalación existente, un navegador o una dirección distintos.

## Datos y límites

Las imágenes son ilustraciones locales. Las ondas se obtienen de las muestras de narración y música incluidas. Se pueden regenerar con `python3 -B prototypes/ux-modernization/make_samples.py`. El transporte usa un reloj de 30 fotogramas por segundo y reproduce narración española y música local con Web Audio. El volumen maestro y las pistas controlan la mezcla. La exportación es una simulación visual. Las ediciones viven en memoria y se pierden al recargar. Solo se conserva la preferencia de tema en el navegador. El idioma de la interfaz del prototipo permanece en español.

La integración deberá reutilizar el reloj, las reglas de vínculo y ajuste, las ondas reales, el historial y los motores del editor. La prueba del prototipo no acredita la compatibilidad de proyectos ni la exportación.

## Evaluación tecnológica

| Opción | Uso y decisión |
| --- | --- |
| NiceGUI y Quasar | Mantener. Ya sirven el editor local y ofrecen controles, separadores y menús. MIT. Facilitan reutilizar callbacks y pruebas Python. |
| Vue | Usar componentes aislados si un gesto necesita estado complejo. MIT. NiceGUI ya utiliza Vue y Quasar. |
| Tailwind CSS | Mantener utilidades disponibles y usar variables CSS para tokens de diseño. MIT. Evitar una cadena de compilación adicional para el tema. |
| Konva | Evaluar si las mediciones de proyectos grandes justifican canvas. MIT. Implicaría adaptar eventos y accesibilidad; DOM y SVG cubren los gestos actuales. |
| WaveSurfer.js | Sus regiones pueden servir para edición de audio. BSD-3-Clause según el repositorio. La aplicación ya extrae picos y tiene un reloj de mezcla propio; incorporar otro reproductor aumenta la coordinación necesaria. |
| Lucide | Candidato para iconos SVG locales. ISC con avisos de iconos derivados bajo MIT. Mantener los avisos al distribuirlos. |
| PySide6 y Qt Quick | Ofrecen interfaz nativa, con coste de migración, empaquetado y revisión de licencias LGPL/GPL o comercial. No se ha identificado una limitación que justifique el cambio. |
| React o Vue independiente | Permitirían un frontend separado y pruebas de navegador. Añaden empaquetado y una frontera API. Reservar esta opción para una limitación demostrada del stack actual. |

La integración conservará el funcionamiento local en macOS y los formatos actuales. Se medirán latencia de gestos, uso de memoria y sincronización con proyectos reales. Fuentes técnicas en el diseño OpenSpec.

## Valores de configuración

En Configuración de aplicación → Proyectos nuevos, recorre Vídeo, Audio, Subtítulos y Narración. Ajusta los deslizadores o escribe un valor preciso. Prueba las tarjetas de resolución, las muestras de color, los interruptores y la escucha de las muestras locales. Vista previa muestra el borrador y Restaurar sección recupera los valores iniciales de la sección activa. Cancelar descarta los cambios. Guardar conserva las preferencias de ejemplo en memoria.


## Ajustes de montaje

El historial permanece a la derecha de las pistas y permite volver a estados anteriores. El zoom está junto al título y los fps. Arrastra un clip sobre otro para insertarlo y desplazar los bloques afectados. Mantén Alt para mover solo la selección y separar los vínculos que cambien de posición relativa. El intervalo automático sigue el final actual.

En los modales de pista, ajusta los volúmenes con las barras. En Subtítulos, el color de texto propone un fondo contrastante que puedes cambiar. Ajusta tamaño y opacidad con las barras. Cada frase tiene dos extremos sobre la onda de la narración; arrástralos o usa las flechas del teclado. Los cambios se aplican al guardar y se descartan al cancelar.

La prueba específica se ejecuta con `node prototypes/ux-modernization/verify-refinements.cjs` en el mismo entorno de Playwright indicado arriba.

## Audio y visibilidad

La narración de ejemplo contiene frases originales en español generadas con la voz Mónica de macOS. La música procede del archivo incluido en el repositorio `media/viacheslavstarostin-background-music-642002.mp3` (Corporate Background Music, Pixabay, 642002). Se incluye un fragmento local de 18 segundos. No se incluyen audios de proyectos privados.

El ojo de Narración, Música y Audio vídeo muestra u oculta sus bloques en la línea temporal. El ojo apagado silencia la pista en la vista previa. Al encenderlo recupera su volumen configurado. El cursor sigue avanzando con pistas ocultas y la vista se desplaza para mantenerlo visible.

Los WAV y las ondas se incluyen en el repositorio. Para regenerarlos en macOS, ejecutar `python3 -B prototypes/ux-modernization/make_samples.py` con `say` y `ffmpeg` disponibles. La demo no necesita esas herramientas para reproducirse.

La regla comienza con una escala más amplia y dispone de 32 segundos como mínimo. La duración del montaje no cambia. El historial ocupa una columna lateral ampliada. Las acciones de configuración, idioma, ayuda, información y guía están siempre visibles en la cabecera.

Shift y clic añade o quita clips de la selección. Arrastra un clip seleccionado para mover el conjunto.
