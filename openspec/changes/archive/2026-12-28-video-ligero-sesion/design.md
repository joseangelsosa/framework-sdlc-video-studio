# Diseño
FFmpeg crea una copia MP4 de menor resolución y tasa de fotogramas sin recortar ni reordenar. El original se conserva temporalmente durante la sesión. La importación compara duraciones y comprueba el audio requerido antes de usar el original. La persona debe aportar la misma grabación desde el mismo inicio. La duración por sí sola no acredita identidad del contenido.

## Patrones de diseño
Separar la preparación multimedia del importador y de la interfaz. Reutilizar la inspección de vídeo existente. Validar la correspondencia temporal antes de construir los clips.
