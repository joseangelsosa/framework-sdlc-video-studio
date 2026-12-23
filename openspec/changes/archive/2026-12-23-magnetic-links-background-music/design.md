# Diseño

Cada bloque guarda el estado del enlace. Al mover clips, la lógica incluye los compañeros enlazados y valida el desplazamiento completo. Los bordes siguen ajustándose de forma independiente.

El catálogo conserva los enlaces públicos de las fichas y archivos de Pixabay. FFmpeg prepara muestras de 20 segundos. Al elegir una pista se descarga el archivo completo al proyecto y se guarda su procedencia. La música se repite si es más corta que su tramo y se limita a la duración del montaje. Los niveles iniciales son voz al 100% y música al 20%. El mezclador aplica ambos niveles sin normalización automática y limita los picos.
