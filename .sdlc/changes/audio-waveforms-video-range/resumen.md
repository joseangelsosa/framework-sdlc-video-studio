# Ondas y cierre de vídeo

## Alcance e hito
Ondas y guías de audio, marcas de salida persistentes, fade musical y catálogo de Pixabay con URL personalizada. Hito de implementación y revisión preparado.

## Decisiones
El responsable aprobó la ficha con «apruebo, continúa». La música mantiene su repetición. Sin marcas se exporta todo el montaje. Los límites se fijan en el cursor mediante controles independientes. La búsqueda se abre en otra pestaña.

## Correcciones
2 ciclos consumidos. El primero corrigió una fixture de persistencia y añadió la comprobación de exportación. El segundo ajustó la guía de voz al redimensionar su imagen enlazada. Referencias en corrections/.

## Candidata y comprobaciones
Candidata 12e902ac7a10f4e792deb179cd25b1f9b6dd50aa2a018133a1527e671d3dd745.

La suite ejecutó y superó 47 pruebas sin omisiones. OpenSpec validó todos los cambios y especificaciones en modo estricto. La exportación de prueba verificó duración y atenuación con FFmpeg. La sintaxis JavaScript y git diff --check fueron correctos.

La matriz QA vincula los ocho escenarios con pruebas ejecutadas. El control de revisión está listo. La conexión directa a Pixabay no resolvió DNS, por lo que la descarga real y los gestos en navegador quedan pendientes de comprobación manual. Se usaron respuestas HTTP simuladas para la resolución de páginas.

## Aceptación
Pendiente de aceptación de esta candidata. No se realizaron commits ni publicación.

## Cierre de la versión estable
Decisión del responsable: vale, tenemos versión estable. Guarda todas las specs abiertas, y hagamos commit y push.

Candidata aceptada: `ba33b2e86dda0edcd5d678369e10917cf9f87596e4956b4a3598d9fad74356f9`

Archivo OpenSpec: `openspec/changes/archive/2026-12-23-audio-waveforms-video-range`. Comprobaciones actualizadas y control de aceptación correcto.
