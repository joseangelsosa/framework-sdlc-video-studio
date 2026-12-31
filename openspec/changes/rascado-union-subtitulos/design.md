## Diseño
La regla actualiza localmente el cursor durante el gesto y confirma la posición al soltar. En pausa se mantiene silenciado el audio. Las frases conservan sus tiempos de origen. La división reparte palabras según el punto de corte y conserva el separador para reconstruir el texto. La unión incorpora el texto y la duración al bloque anterior. Las extensiones entre escenas se conservan con el proyecto y la exportación.

## Patrones de diseño
Separar el cálculo de límites y texto del gesto visual. Validar las operaciones en el servidor y compartir la composición entre vista previa y exportación. Mantener compatibilidad con proyectos sin metadatos de unión.
