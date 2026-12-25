# Vista previa en vivo

La petición inicial sustituye el botón que generaba una vista previa por reproducción con Espacio. Desde el cursor de montaje se pueden inspeccionar y reproducir imágenes, vídeo, audio y subtítulos, tanto dentro como fuera de las marcas de exportación. El MP4 sigue usando el intervalo de salida seleccionado.

El MVP anterior aplicaba las cortinillas y el fundido final de música al mismo intervalo en vista previa y exportación. En el selector interactivo, la persona eligió «Aplicarlos solo al exportar (recomendado)» para los fundidos visuales y «Sin fundido en la vista previa (recomendado)» en una consulta separada sobre el fundido final de música. Las disoluciones entre clips contiguos se mantienen en el visor.

OpenSpec valida el cambio en modo estricto. La revisión funcional previa confirma que el visor recorre todo el montaje y aplica disoluciones de clips, y que la exportación conserva sus marcas y aplica los fundidos de salida. Propuesta SemVer mayor al publicar por la sustitución del flujo documentado de generación de la vista previa MP4.

## Implementación y comprobaciones

El visor resuelve recursos, intervalos fuente, ganancias, subtítulos y disoluciones mediante `video_studio/live_preview.py`. `live_preview.js` controla el reloj, la carga, búsqueda, pausa y avance del cursor. La interfaz invalida la reproducción al editar o abrir otro proyecto. Si el navegador no decodifica un medio, se prepara ese recurso bajo demanda. La exportación sigue usando FFmpeg y sus marcas.

- 1.1: referencia de ayuda guardada antes de editar. La comprobación de `tools/check_help_updates.py` pasó para getting-started, timeline, range, dissolves, fades, music, video-clips y export.
- 1.2 y 3.1–3.2: `tests/test_live_preview.py` verifica intervalos, huecos, fuentes, ganancias, pistas, subtítulos y disoluciones. `tests/live_preview_transport.js` verifica el transporte con reloj y medios simulados, incluidas búsquedas, teclado, pausa y cambio de proyecto.
- 1.3 y 2.1–2.3: catálogo e historial regenerados; documentación y ayuda actualizadas. Las pruebas de interfaz verifican el visor y la exportación cancelable.
- 3.3: la suite incluye pruebas de fundidos, exportación y cancelación. OpenSpec estricto pasó. La candidata `ae06a00221f21418089213242f8b0f9a269ffa3ffa5fecf4cb463008e25fe210` pasó 202 pruebas, sin omisiones, usando el entorno .venv.
- Ciclo de corrección 1/2: el primer control usó Python del sistema sin NiceGUI/httpx y encontró dos pruebas que esperaban el botón anterior. Se adaptaron las pruebas y se ejecutaron los controles con PATH del entorno del proyecto. Las evidencias de ambas ejecuciones están en `checks/`.

## Corrección de revisión

El ciclo 2/2 corrige la inspección continua al arrastrar la regla, los fondos negros de visuales y huecos, las cancelaciones de reproducción durante búsquedas y el límite de reproducción. La precarga del siguiente segundo no bloquea el tramo actual. El fin incluye las posiciones ocupadas del montaje y los subtítulos desplazados activos, siguiendo la duración de la línea de tiempo para la música desactivada.

Las regresiones de transporte y regla se ejercitan en `tests/live_preview_transport.js` y `tests/live_preview_ruler.js`. La candidata `a37d633f485a7a1f9ffcda182d85edf5c652fa14df14780903be85a83de8dff5` pasó 204 pruebas sin omisiones y OpenSpec estricto mediante `ensure-checks` con el entorno del proyecto.

## Revisión QA pendiente de cierre

La revisión independiente de la candidata `a37d633f485a7a1f9ffcda182d85edf5c652fa14df14780903be85a83de8dff5` comprobó en Chrome el arrastre en vivo, reproducción y pausa, cruce de marcas, huecos, tres pistas con ganancias y subtítulos, cambios de posición durante una carga y recuperación tras un fallo de medio. No se capturó la señal de audio. La matriz preliminar `qa-coverage-draft.json` identifica la cobertura parcial y los escenarios sin pruebas automatizadas suficientes.

El gate permanece bloqueado porque faltan la revisión de la candidata y la matriz QA aceptada. Hay dos ciclos de corrección consumidos. Los escenarios de carga durante una búsqueda, recurso ausente, mezcla, teclado y progreso requieren completar la evidencia automatizada. La inscripción de actividad de los agentes de definición e implementación no pudo realizarse con sus nombres de ejecución porque el registro solo admite los perfiles configurados; los modelos efectivos no se verificaron mediante metadatos de proveedor.

## Verificación complementaria

Se ampliaron las pruebas del transporte para carga tardía, recurso ausente y recuperación, mezcla, teclado, disolución y sustitución del plan. La prueba de interfaz comprueba progreso visible, estado de éxito y cancelación con indicador indeterminado. Las comprobaciones configuradas pasaron con 204 pruebas y cero omisiones, además de OpenSpec estricto.

La candidata `333ed630a19a3a350e719fd7a92666e383713494b1cb8ea2819bcb18e1bf4dee` obtiene `ready` en el gate SDLC. La matriz vigente está en `qa-coverage.json` y la revisión en `review.json`. Los ensayos anteriores en Chrome verificaron medios reales y navegación. Las pruebas nuevas de transporte simulan el DOM y los medios. Quedan sin medir la señal de audio, los píxeles de composición y la latencia en montajes grandes.

## Decisión de versión

La persona eligió publicar como 1.2.0. Se considera una ampliación del editor que conserva los formatos ZIP y MP4. El flujo de revisión pasa al cursor y a Espacio. La propuesta inicial de versión mayor queda sustituida por esta decisión. La revisión de escritorio puede dar lugar a cambios posteriores.
