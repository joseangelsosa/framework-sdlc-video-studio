# Diseño

El mezclador controla el reloj durante la reproducción y programa fuentes al abandonar la espera. La preparación de medios anticipa la posición de origen de cada vídeo. Una espera prolongada solicita una copia del intervalo utilizado, con desplazamiento local y caché independiente del original. Si falla, se informa y se puede buscar otra posición.

## Patrones de diseño
Separar el reloj y mezcla del control del visor, y la preparación de archivos en el servidor. Las pruebas ejercitan ambos lados y los recortes.
