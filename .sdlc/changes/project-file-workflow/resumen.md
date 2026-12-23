# Abrir y guardar proyectos

## Decisiones
El responsable solicita sustituir Proyecto y ajustes por Abrir y Guardar. Se constató que el editor copiaba las imágenes, narraciones y música en `workspace/<proyecto>/assets/`. En el refinamiento se confirmó una copia automática de trabajo y un único ZIP autocontenido por guardado, con JSON completo y recursos. Las carpetas temporales se liberan al cambiar o cerrar la sesión, con aviso de cambios pendientes. El ZIP de creación inicial y los controles funcionales de voz, pronunciación y fundidos se conservan. Se mantiene una entrada independiente de herramientas locales. Las carpetas de proyectos anteriores y los MP4 exportados se conservan.

## Diseño e implementación
`video_studio/project_files.py` crea y abre archivos ZIP versionados mediante streaming, valida el manifiesto y las rutas, copia proyectos anteriores y controla cada espacio temporal. `Project.from_data` reutiliza las validaciones del proyecto y la copia de trabajo incluye selección, escala y resolución. `ui.py` implementa apertura, guardado, avisos de cambios y cierre. Se actualizan el catálogo de operaciones de archivo, los ocho temas de ayuda y los documentos. Las exportaciones MP4 se guardan en `workspace/exports/`.

El refinamiento y la segunda lectura funcional están registrados en `refinement.json` y `functional-review.json`. La segunda ronda de preguntas concretó el formato y la limpieza. Se ajustaron los deltas de narración y creación manual para evitar contradicciones y se revisó la persistencia de resolución final.

## Verificaciones y ciclos
- 133 pruebas ejecutadas y superadas con el intérprete de `.venv`; OpenSpec estricto correcto (19 elementos). La primera ejecución con el Python del sistema falló por carecer de NiceGUI; se ejecutó nuevamente con el entorno ya disponible sin modificar las dependencias.
- `test_project_files` verifica el ZIP después de eliminar la raíz temporal, todos los campos y recursos, validación de referencias, corrección de nombre, apertura anterior y conservación de originales; `test_project_file_ui` usa el cliente simulado real de NiceGUI para abrir, guardar, detectar cambios, rechazar un archivo inválido y limpiar al cambiar y cerrar.
- Los ocho temas afectados superan `tools/check_help_updates.py` respecto a la referencia previa. El catálogo del historial y las operaciones de archivo coinciden con la documentación.
- Un ciclo de corrección: la prueba comparaba rutas equivalentes con `/var` y `/private/var` en macOS, corregida la expectativa. Sin ciclos adicionales.
- La simulación comprueba el aviso al cambiar de proyecto y el cierre de la sesión. La notificación de cierre de la página usa el aviso nativo `beforeunload`; no se realizó una prueba en navegador gráfico. Un cierre forzado del proceso puede dejar archivos temporales sujetos a la limpieza del sistema operativo.

## Candidata
`84a3c73c171865715ab68c9cb890768a34c569bd940fefc84a20062f52231f56`

Matriz QA y revisión semántica registradas. Candidata aceptada.

## Ajuste solicitado antes de la aceptación
El responsable pidió guardar por defecto en Documents/Video Studio. Se propone la ruta `~/Documents/Video Studio/<título del vídeo>.zip` y se crea la carpeta al primer guardado. Se actualizaron la ficha, los requisitos, el diseño, la ayuda y la documentación; la prueba interactiva comprueba que la carpeta se crea al confirmar y contiene un único ZIP. Se repitieron la suite de 133 pruebas y OpenSpec estricto, con resultados satisfactorios. El usuario indicó que probará la candidata antes de aceptarla.

## Cierre
Decisión del responsable: «apruebo, guarda y commit y push».

Candidata aceptada: `84a3c73c171865715ab68c9cb890768a34c569bd940fefc84a20062f52231f56`. Gate de aceptación correcto.

Archivo OpenSpec: `openspec/changes/archive/2026-12-23-project-file-workflow`. Se sincronizaron cuatro capacidades y las 18 especificaciones vigentes superaron la validación estricta.
