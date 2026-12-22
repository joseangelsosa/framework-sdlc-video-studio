# mvp-video-studio

## Alcance e hito

MVP local de proyectos, intercambio, montaje y narración opcional con Kokoro existente. Plan preparado para implementar las tareas de OpenSpec tras presentar el hito.

## Decisiones

- Responsable del proyecto aprobó el alcance y las tecnologías en la conversación con «sí, pero considera que ya tengo en mi mac el modelo de construcción de audio…». Se incorpora Kokoro local según la documentación de tts-evaluation.
- El responsable autorizó el hito de implementación presentado con «revisado. continuá».
- El responsable solicitó instalar las herramientas faltantes y revisar la candidata con «las librerías y herramientas que no estén disponibles instálalas…».
- La instalación de dependencias, commit, publicación y despliegue requieren instrucciones específicas.

## Correcciones

2 de 2 ciclos consumidos. Los registros en corrections conservan la corrección de rutas temporales en macOS y la protección del audio durante la síntesis.

## Candidata y comprobaciones

Candidata `eb68d8b87d4d3587ab15da38d93bbd82582eac575b75cd9098b0cb0adbdb64f8`. La implementación incluye servicios de proyecto, intercambio, montaje, narración e interfaz local. Las 11 tareas están marcadas en OpenSpec.

- Comprobación `unit` en `checks/02c83540-cdb1-4452-b8fe-5c4a7a885766.json`. Se ejecutaron 15 pruebas, 14 superadas y una omitida por falta de FFmpeg y FFprobe.
- Comprobación `openspec` en `checks/afb9f1a6-436c-4973-a229-9ee1139e68dd.json`. Validación estricta correcta.
- Se ejecutó el adaptador real con el Python de `tts-evaluation`, caché local y español ef_dora a 0.9. Produjo un WAV de 2.55 s a 24 kHz. Backend observado CPU.
- NiceGUI y FFmpeg no estaban disponibles. La interfaz no se abrió y el montaje real queda pendiente de comprobar en un entorno con esas dependencias.
- Revisión semántica registrada en `review.json`. Se corrigió el conflicto entre síntesis e importación simultáneas. La limitación de entorno queda abierta para aceptación.

## Revisión con dependencias instaladas

- Se instaló NiceGUI 3.19.0 en `.venv` con Python 3.11. Homebrew instaló FFmpeg y FFprobe 9.1. Durante la instalación Homebrew actualizó dependencias y limpió cachés, incluyendo la actualización de ca-certificates y xz y el enlace de OpenSSL 4.
- `pip check` no detectó dependencias incompatibles. `checks/105add39-a416-405b-89dc-5ae0716fcaed.json` registra las 15 pruebas superadas, incluida la prueba de montaje real. `checks/3bf16893-3fc2-4212-9523-f018d80aa792.json` registra la validación OpenSpec estricta.
- En el navegador se creó y reordenó un proyecto, se validaron entradas incompletas y se generó narración con Kokoro. Con un lanzador temporal se abrió un proyecto completo y se exportó un MP4. FFprobe confirmó H.264, AAC, 1920 × 1080 y 30 fps. Se verificó el orden de las imágenes mediante fotogramas.
- El comando documentado `python -m video_studio.ui` falla al servir la página por los imports relativos durante la reejecución de NiceGUI. Hallazgo bloqueante en `review.json`. La candidata requiere corregir el inicio y repetir las comprobaciones. Los dos ciclos de corrección ya se consumieron.

## Corrección del inicio

El responsable autorizó «vale, entiendo el problema. Resuelve el error». El cambio `fix-nicegui-startup` corrigió las importaciones y añadió una prueba de regresión. El navegador mostró la interfaz con el comando documentado.

La candidata actual es `bae3c9d1fd8532d0cd167c53273a1fdfad8a6d631e87d60d2918c384887dfd91`. Las nuevas comprobaciones de este cambio están en `checks/e8b52b96-205c-46e4-b667-3b1b2e643326.json` y `checks/54d94362-dc40-4c41-b967-9271b7e17073.json`. Pasaron 16 pruebas y la validación OpenSpec. El hallazgo queda resuelto en `review.json`. Los ciclos del MVP permanecen en 2 de 2.

## Cierre

- El responsable aceptó la candidata `bae3c9d1fd8532d0cd167c53273a1fdfad8a6d631e87d60d2918c384887dfd91` con «revisado y aceptado. continúa». La aceptación consta en `acceptances/bae3c9d1fd8532d0cd167c53273a1fdfad8a6d631e87d60d2918c384887dfd91.json`.
- Archivo OpenSpec en `openspec/changes/archive/2026-12-22-mvp-video-studio`. Las especificaciones se sincronizaron.
- Tras archivar, las cinco especificaciones validaron en modo estricto y las 16 pruebas pasaron. OpenSpec emitió advertencias no bloqueantes por los encabezados de las propuestas en español.
- La huella tras el archivo y la actualización de la comprobación global es `b681dd45f4882695cccfa7df334e08f58915267b5d8dffb5ef764fb719ab458b`. La comprobación y el README ahora validan OpenSpec sin depender de un cambio activo archivado.
