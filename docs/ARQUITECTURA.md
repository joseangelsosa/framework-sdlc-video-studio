# Arquitectura de Video Studio

## Situación actual

La aplicación ya separa reglas temporales (`timeline.py`, `ripple.py`), proyecto (`project.py`), archivos (`project_files.py`) y montaje (`render.py`). La pantalla principal (`ui.py`) concentra construcción visual, acciones, estado, operaciones asíncronas y coordinación. `timeline_view.py` y `timeline_ripple.js` presentan e interactúan con la línea temporal, mientras `ripple.py` aplica reglas relacionadas en Python. El almacenamiento también depende de resoluciones expuestas por renderizado. Estos puntos complican extender el editor y requieren tratamiento gradual.

## Dirección

- **Dominio:** proyecto, recursos, clips, intervalos y reglas de edición; sin dependencia de NiceGUI ni de procesos externos.
- **Aplicación:** estado de sesión y casos de uso que coordinan dominio, historial y operaciones de infraestructura. `editor_session.py` inicia esta separación para la sesión y sus huellas; conserva por ahora el diccionario que utiliza la interfaz.
- **Presentación:** NiceGUI y el adaptador de la línea temporal muestran estado y traducen gestos a acciones. La visualización anticipada en JavaScript debe coincidir con la validación del dominio.
- **Infraestructura:** lectura y guardado ZIP, almacenamiento, FFmpeg y narración. El punto de entrada compone las piezas.

La dirección se inspira en MVC sin imponer clases o capas vacías. Las dependencias nuevas deben apuntar hacia reglas y casos de uso, no desde el dominio a NiceGUI. Se extraerán casos de uso con pruebas, manteniendo el comando de inicio y compatibilidad de proyectos. No está terminada la separación: gran parte de la coordinación permanece en `ui.py` y el modelo aún incluye persistencia.

## Próximo cambio: vídeo y cortes

Modelar fragmentos con su recurso e intervalo fuente en el dominio; centralizar inserción, división y propagación atómica en casos de uso; mantener arrastre y selección en presentación; aplicar el mismo montaje a vista previa y exportación mediante infraestructura. Antes de ampliar las reglas magnéticas, contrastar y probar el comportamiento de Python y JavaScript, evitando que discrepen. No trasladar de golpe el editor ni cambiar los formatos sin migración y pruebas de reapertura.
