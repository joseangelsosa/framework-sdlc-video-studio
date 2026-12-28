# Diseño

La interfaz muestra un diálogo persistente durante la preparación del original. El trabajador de FFmpeg comunica su avance mediante una cola que la interfaz consulta periódicamente. La fase de guardado y la comprobación final muestran actividad sin porcentaje. El diálogo se cierra al terminar o fallar y el modal de sesión conserva sus controles.

## Patrones de diseño
Se reutiliza el seguimiento de FFmpeg existente. El trabajador comunica datos y la interfaz actualiza sus propios controles desde el bucle de eventos.
