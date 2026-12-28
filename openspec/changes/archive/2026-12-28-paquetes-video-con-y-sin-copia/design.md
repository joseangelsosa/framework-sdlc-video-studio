# Diseño
La opción previa a la subida determina si se genera una copia ligera o se usa directamente el archivo recibido. En ambos casos se inspecciona el vídeo y se conserva la referencia temporal para importar la respuesta.

El ZIP exterior contiene dos ZIP independientes. Ambos conservan el identificador, prompt y adjuntos; el segundo indica que se use el vídeo compartido previamente en la misma conversación. Se ofrecen también descargas individuales. Los vídeos se guardan sin recomprimir dentro de los ZIP.

## Patrones de diseño
Separar inspección y compresión del empaquetado y de la interfaz. Verificar los contenidos y la identidad temporal con pruebas de archivos y flujo.
