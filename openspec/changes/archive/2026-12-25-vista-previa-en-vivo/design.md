## Contexto

El cursor y las marcas de exportación ya se expresan en fotogramas de una línea de tiempo de 30 fps. El visor actual reproduce un MP4 derivado de una instantánea del proyecto. El cambio usa la posición del montaje como referencia para inspección, audio, visuales, subtítulos y disoluciones.

## Decisiones

- Consultar el proyecto activo y resolver recursos y tiempos de fuente por posición de montaje. El intervalo de reproducción abarca el montaje y puede atravesar las marcas manuales en ambas direcciones mediante navegación o reproducción.
- Componer en el cliente los medios y capas visibles con un reloj común. Se admite preparar medios individuales bajo demanda cuando el navegador no pueda leer directamente un recurso. La preparación de un recurso ajeno a la posición actual no impide reproducir el tramo listo.
- Reflejar el cursor durante reproducción y sincronizar las posiciones de pausa y búsqueda con el estado del editor. Invalidar eventos o respuestas obsoletas de otro proyecto, de una búsqueda anterior o de una revisión anterior del montaje.
- Aprovechar la edición y el render existentes para calcular intervalos de fuente, ganancias, disoluciones y estilo de subtítulos. Evitar que el motor de exportación dependa de la reproducción del navegador.
- Aplicar cortinillas de los extremos y el fundido final de música solo al exportar. La composición en vivo conserva las disoluciones configuradas entre clips y la ganancia de música al atravesar las marcas.

## Patrones de diseño

Separar modelo de reproducción, transporte y presentación siguiendo la arquitectura del editor. El modelo traduce el proyecto a recursos e intervalos temporales y puede probarse sin iniciar NiceGUI. Un controlador de reproducción mantiene el reloj y aplica búsqueda, reproducción, pausa e invalidación. El visor compone visuales y subtítulos, y la línea de tiempo muestra el cursor. Verificar los límites mediante pruebas del modelo y comprobar que el visor y la línea de tiempo usan la misma posición durante una prueba integrada.

## Riesgos

Un navegador puede demorar la carga o denegar la reproducción de audio. Visibilizar cuándo se prepara un recurso o cuándo falla, evitar que audio anterior siga sonando y mantener el control del cursor. Comprobar la sincronización en huecos, cortes y cambios de proyecto. El prototipo valida el comportamiento funcional en el entorno local y conserva la exportación como referencia del resultado final.
