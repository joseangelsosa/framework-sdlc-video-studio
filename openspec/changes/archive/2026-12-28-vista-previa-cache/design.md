# Diseño

El editor ocupa el ancho disponible y permite desplazamiento vertical cuando la pantalla es pequeña. La vista previa conserva su relación de aspecto. Los controles permiten ir al inicio, reproducir, pausar e ir al final.

La caché de imágenes se prepara en segundo plano al incorporar o abrir recursos. Mientras se prepara se muestra la imagen original. La reproducción evita avisos de preparación repetidos.

## Patrones de diseño
Separar la preparación de recursos del reloj de reproducción y reutilizar el almacenamiento temporal del proyecto.
