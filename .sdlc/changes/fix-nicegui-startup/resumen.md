# fix-nicegui-startup

## Alcance e hito

Corregir el fallo del comando de inicio documentado y comprobar la interfaz real. El hito incluye una prueba de regresión.

## Decisiones

- El responsable solicitó «vale, entiendo el problema. Resuelve el error» tras la revisión de mvp-video-studio. Autoriza esta corrección específica.

## Correcciones

0 de 2 ciclos consumidos.

## Candidata y comprobaciones

Candidata `bae3c9d1fd8532d0cd167c53273a1fdfad8a6d631e87d60d2918c384887dfd91`.

- Se cambiaron las importaciones de `video_studio/ui.py` a importaciones absolutas. `tests/test_startup.py` reproduce la carga del archivo sin paquete padre.
- `checks/d45eadaf-43e7-4753-a9be-0da425e52968.json` registra 16 pruebas superadas, incluido el montaje real.
- `checks/02907040-12e0-46bb-a433-67c4b741ae44.json` registra OpenSpec válido para el MVP. `openspec validate fix-nicegui-startup --strict --no-interactive` también terminó correctamente.
- Se ejecutó `.venv/bin/python -m video_studio.ui` desde la raíz y el navegador mostró Video Studio en el puerto 8080. Se detuvo el servidor al finalizar.
- Revisión semántica sin hallazgos pendientes, registrada en `review.json`.

## Cierre

- El responsable aceptó la candidata `bae3c9d1fd8532d0cd167c53273a1fdfad8a6d631e87d60d2918c384887dfd91` con «revisado y aceptado. continúa». La aceptación consta en `acceptances/bae3c9d1fd8532d0cd167c53273a1fdfad8a6d631e87d60d2918c384887dfd91.json`.
- Archivo OpenSpec en `openspec/changes/archive/2026-12-22-fix-nicegui-startup`. Las especificaciones se sincronizaron.
- Tras archivar, las cinco especificaciones validaron en modo estricto y las 16 pruebas pasaron. OpenSpec emitió advertencias no bloqueantes por los encabezados de las propuestas en español.
- La huella tras el archivo y la actualización de la comprobación global es `b681dd45f4882695cccfa7df334e08f58915267b5d8dffb5ef764fb719ab458b`. La comprobación y el README ahora validan OpenSpec sin depender de un cambio activo archivado.
