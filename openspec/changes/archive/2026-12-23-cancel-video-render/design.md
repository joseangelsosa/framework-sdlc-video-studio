## Context

El editor ejecuta el montaje en un hilo mediante `background.io_bound`. `render_timeline` prepara imágenes, audio, subtítulos y la codificación final en una carpeta temporal; cada invocación usa `run` o `run_encoding`. El resultado se publica mediante reemplazo atómico y el editor reserva el nombre del MP4 final.

## Decisions

- Un control por render mantiene el estado de cancelación y el proceso hijo activo bajo un bloqueo. Cancelar marca el trabajo y detiene únicamente ese proceso, incluso si se registra después de la petición. El trabajador espera y reaprovecha la salida de los procesos y levanta una excepción que distingue cancelación de error. Las fases Python comprueban la cancelación entre bloques, escrituras de audio y frases de subtítulos.
- La confirmación del resultado se sincroniza con el mismo control: antes de publicar se comprueba la cancelación y se reemplaza el destino de forma atómica; después la cancelación ya no se acepta. El directorio temporal se elimina por su contexto normal y la interfaz elimina únicamente su reserva o salida parcial. Las exportaciones anteriores y la vista previa previa válida se conservan; no se inicia una descarga incompleta.
- La barra muestra Cancelar solo para vista previa y exportación. Mientras el trabajador concluye, el botón se desactiva y muestra un mensaje de cancelación. La interfaz mantiene ocupado el render hasta la limpieza y al concluir permite trabajar de nuevo. Los mensajes de progreso pendientes no sustituyen el aviso. El cierre de la sesión cancela un render activo antes de liberar su raíz temporal.
- Las llamadas existentes a las funciones de render sin un control siguen siendo válidas; otras operaciones mantienen su interfaz de progreso.
