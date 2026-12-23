# ux-guided-editor

## Alcance e hito

Interfaz por pasos, detalles agrupados, voz automática y editable por bloque, generación de narraciones pendientes y zoom con audio visible cuando existe. Hito de implementación y revisión de las tareas 1 a 5.

## Decisiones

El responsable del proyecto aprobó el alcance presentado con «vale, pues sí es un cambio independiente al anterior». Se mantiene el historial del cambio anterior.

## Correcciones

0 de 2 ciclos consumidos.

## Candidata y comprobaciones

Pendientes de implementación.

## Comprobación de interfaz

Se abrió un proyecto temporal con guiones español e inglés. Se comprobó la selección de voz inglesa, la generación al pulsar un bloque y la reducción del zoom. Se corrigió un aviso que intentaba usar un elemento eliminado al actualizar la lista. Se reservó un ciclo de corrección para este fallo.

## Revisión de candidata

Candidata `1bf3a793d790a347895713abe114b3d453f6e39ec0d6459a7ed3755beada28b4`. Revisión de selección de voz, generación, persistencia, navegación y pistas. Dos ciclos de corrección consumidos y hallazgos resueltos. La comprobación en navegador cubrió la interfaz antes del último ajuste de estado de voz, cubierto después por prueba unitaria.

- `.sdlc/changes/ux-guided-editor/checks/6707a25d-aa95-4918-a681-931c842b648d.json`
- `.sdlc/changes/ux-guided-editor/checks/f911fdef-7dd6-47bc-bf6f-d9e3d556d064.json`

28 pruebas superadas sin omisiones y validación OpenSpec estricta correcta. Pendiente de aceptación de la candidata.

## Cierre

El responsable aceptó la candidata con «vale». Se registró la aceptación y se archivó el cambio en `openspec/changes/archive/2026-12-23-ux-guided-editor`. OpenSpec sincronizó las especificaciones.
