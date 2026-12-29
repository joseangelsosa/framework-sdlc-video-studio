# Diseño
El panel Proyecto contiene tarjetas cuadradas en una cuadrícula alineada al inicio. Guardar, Música, Volúmenes y Voz ocupan la primera fila cuando caben cuatro columnas. Volúmenes abre un diálogo con niveles independientes de voz, música y audio de vídeo. Las acciones de pista siguen disponibles.

Los nombres de pistas se alinean a la izquierda y las acciones a la derecha en tres posiciones reservadas. La cabecera de pista usa 180 px en el dibujo, las marcas, los gestos y la reproducción. Se conserva el desplazamiento horizontal.

## Patrones de diseño
Se reutilizan el catálogo de operaciones, la validación de niveles y los controles existentes. Una anchura compartida en el código de geometría mantiene sincronizados los cálculos de la línea temporal.
