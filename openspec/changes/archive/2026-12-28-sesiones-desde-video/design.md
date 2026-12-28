# Diseño
La IA detecta el idioma original y pregunta el idioma de salida. Selecciona intervalos de la grabación y decide conservar audio solo cuando coincide el idioma. Para los demás intervalos proporciona guion en el idioma de salida. El ZIP contiene una grabación, dos imágenes y session.json. Los tiempos de origen se expresan en segundos y la secuencia determina el montaje. Se reutilizan clips y recursos del editor. La voz se ajusta al intervalo al generarla y el usuario puede importarla si falla la síntesis. Los idiomas de síntesis disponibles son los configurados en Kokoro.

## Patrones de diseño
Separar validación y construcción del proyecto en el importador, generar el prompt desde el contrato y reutilizar el modelo de clips. La interfaz delega la lectura y muestra errores. Las pruebas verifican tiempos, recursos y exclusión de audio.
