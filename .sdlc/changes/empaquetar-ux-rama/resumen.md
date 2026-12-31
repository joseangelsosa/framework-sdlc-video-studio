# Empaquetar la interfaz de la rama

El lanzador `python -m video_studio.ui_rama` sirve en localhost los recursos literales de `prototypes/ux-modernization` de HEAD (`c0fb0f9`). Abre el navegador después de reservar el puerto. Admite `--port` y `--no-browser`. Se mantienen las entradas anteriores y los cambios locales existentes.

La interfaz conserva los datos de ejemplo y la exportación simulada del prototipo. No se conectó el motor de proyectos ni se modificó la interfaz visual.

## Comprobaciones

- Identidad byte a byte de los nueve recursos con HEAD.
- 304 pruebas ejecutadas correctamente y OpenSpec estricto correcto.
- Verificación original de Chrome contra el lanzador, incluidos los botones de personalización.
- Solicitudes HTTP GET y HEAD correctas para la interfaz y rechazadas para recursos ajenos.
- Rueda temporal construida y comprobados los recursos y el punto de entrada, sin instalar dependencias.
- Comprobación de temas de ayuda y puerta SDLC correctas.

No se realizaron commits, publicaciones ni merges.
