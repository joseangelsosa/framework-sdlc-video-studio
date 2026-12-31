## Diseño
El servidor genera miniaturas en caché por recurso y modificación. Para vídeo usa el primer fotograma. El navegador usa imágenes pequeñas en las pistas y conserva el vídeo en el visor. El audio anticipa la carga de clips próximos y recupera formatos incompatibles mediante la preparación existente.

## Patrones de diseño
Separar generación de miniaturas, entrega HTTP y reproducción. Reutilizar la extracción de vídeo existente. Verificar límites de caché, sincronización y errores de recursos.
