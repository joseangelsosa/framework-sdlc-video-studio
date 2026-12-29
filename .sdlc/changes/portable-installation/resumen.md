# portable-installation

Responsable: principal. Propuesta SemVer minor por nuevas capacidades de instalación y compatibilidad.

Se adopta MIT para el código propio según la petición de uso y cambios sin restricciones. El nombre y enlace proceden de la configuración Git local. No se publica ni se instalan dependencias en este entorno.

## Candidata revisada

Huella: c65a4637979ea466e20bd38102caa685836b9ba21f56b0768ab36908d0659287.

Se añadió el instalador desde fuentes para macOS y Windows, preparación y comprobación offline de Kokoro, subtítulos mediante Pillow fuera de macOS, información del autor y licencia MIT. La voz automática se dirige a Apple Silicon y Windows x64; otras arquitecturas pueden instalar el editor sin voz e importar audio.

## Comprobaciones

- SDLC: 279 pruebas superadas sin omisiones y OpenSpec estricto correcto. La última ejecución usó Python 3.12 y Pillow del entorno de herramientas; con el entorno del proyecto faltaba Pillow.
- Se sintetizaron las seis voces sin conexión con el entorno Kokoro existente de macOS. No se instaló un entorno nuevo.
- Se comprobó FFmpeg/FFprobe y sus codificadores en este Mac. Quedan por validar una instalación limpia y una exportación con subtítulos en Windows.
- Ayuda: comprobados installation, local-tools, narration y subtitles contra help-baseline.json.
- Dos ciclos de corrección: paridad de ayuda y aislamiento de traducciones personales, junto con ajustes de caché y seguridad detectados en revisión.

Revisión funcional, matriz QA y revisión técnica en functional-review.json, qa-coverage.json y review.json. Gate SDLC listo para aceptación humana. No se ha realizado commit, publicación ni despliegue.

## Aceptación y cierre

El responsable aceptó la candidata c65a4637979ea466e20bd38102caa685836b9ba21f56b0768ab36908d0659287 y autorizó guardar y subir al repositorio para probar en Windows. Gate de aceptación y comprobaciones vigentes correctos. Versión propuesta 1.5.0 (nuevas capacidades compatibles).
