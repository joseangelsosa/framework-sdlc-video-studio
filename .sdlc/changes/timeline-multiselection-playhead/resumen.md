# timeline-multiselection-playhead

## Alcance e hito

Selección múltiple, movimiento conjunto y marca de inicio. Implementación de interfaz y persistencia descrita en OpenSpec.

## Decisiones

La petición inicial y la aclaración del usuario establecen Shift y arrastre desde un espacio vacío. Las flechas desplazan un fotograma. La marca se guarda en el proyecto. El doble clic abre los detalles del bloque.

## Correcciones

0 ciclos consumidos.

## Candidata y comprobaciones

Implementación en video_studio/timeline_view.py, timeline.py, project.py y ui.py. Se revisó estáticamente el flujo de selección, la validación del movimiento conjunto y la persistencia de la marca. OpenSpec validó el cambio en modo estricto. La sintaxis de Python y JavaScript se comprobó correctamente y git diff --check no informó errores. La interacción en navegador queda pendiente de comprobar. No se ejecutaron pruebas automatizadas.

## Aceptación y cierre

El responsable indicó «probado. cierra, y haz commit y push». Se acepta la candidata actual. La comprobación manual fue comunicada por el responsable. El control automático SDLC permanece sin evidencia de suites y matriz QA para esta candidata.

Candidata antes del archivo: 3bed4cbfcb670b198c6d36a49a080eba6ddb80ea3b98d4f1b76468c1c38598bb.

Archivo OpenSpec: openspec/changes/archive/2026-12-23-timeline-multiselection-playhead/. Especificaciones sincronizadas mediante openspec archive.
