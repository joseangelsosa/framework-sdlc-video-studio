# Editor principal validado

## Alcance y decisión

La entrada habitual `.venv/bin/python -m video_studio.ui` inicia el editor web local y solicita abrir el navegador predeterminado cuando Uvicorn reserva el puerto. `VIDEO_STUDIO_LEGACY=1` conserva la interfaz NiceGUI anterior. `VIDEO_STUDIO_PORT` cambia el puerto y `VIDEO_STUDIO_NO_BROWSER=1` desactiva la apertura automática.

La extensión recordada corresponde al módulo Python `video_studio.ui`. No se encontró un archivo de interfaz `.ui` en la ruta de arranque. La presentación web usa HTML, CSS y JavaScript en `video_studio/web_editor/`, con la sesión y los motores existentes.

Se conserva la propuesta SemVer menor por incorporar el editor principal y mantener la entrada y los formatos anteriores. No se instaló software ni se ejecutaron commit, push o merge. Se conservaron los cambios preexistentes de la rama.

## Correcciones y revisión

Se completó el segundo ciclo de corrección registrado. Se corrigieron la apertura del navegador en el puerto propio, la validación de imágenes, la identidad de recursos sustituidos, el rechazo atómico de recortes, la configuración, los controles de pista y la disolución. El visor detiene el proyecto anterior al cambiar de sesión, busca fotogramas en pausa y recupera búsquedas bloqueadas mediante recursos compatibles vinculados a la revisión.

Se actualizaron el catálogo de operaciones, su documento generado y los temas de ayuda `getting-started`, `projects` y `timeline`. La revisión técnica y QA se registraron en `review.json` y `qa-coverage.json`.

## Comprobaciones

- `PATH="$PWD/.venv/bin:$PATH" python3 -B tools/sdlc/sdlc.py ensure-checks --change validated-ux-primary` completado para la candidata `c29ac2c6b6f84a65bf5722ec226b20f1a9fc9b520644f886826fc5d4c45d3c99`.
- Unidad con el entorno del proyecto, 299 pruebas superadas. OpenSpec estricto, 49 elementos superados.
- Chrome con Playwright desde el módulo habitual verificó edición, historial, ZIP, sustitución de imágenes, reproducción y pausa de WAV, disolución y corte, cambio de proyecto y vídeo sintético con audio y búsqueda a 1,5 s.
- La apertura automática se verificó con un navegador sustituto local. Las pruebas unitarias verifican que no se solicita apertura si el servidor falla. Se probó exportación real a 360p.
- Ayuda verificada con `tools/check_help_updates.py` para los tres temas. `git diff --check` superó la comprobación.

La primera ejecución SDLC utilizó Python del sistema y carecía de dependencias de prueba. Se repitió con el entorno virtual. Otra ejecución terminó con pruebas superadas pero la candidata cambió durante la prueba. La última ejecución corresponde a la huella indicada.

## Estado

La candidata queda preparada para validación humana. `gate` conserva la tarea 2.2 pendiente de aceptación. No se ha archivado el cambio. Safari y Windows quedan fuera de las plataformas comprobadas en esta sesión.
