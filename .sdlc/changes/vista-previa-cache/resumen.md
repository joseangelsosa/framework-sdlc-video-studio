# Vista previa y espacio de montaje

## Resultado

El editor adapta su distribución al ancho disponible y permite desplazarse hasta las pistas en ventanas pequeñas. La vista previa ofrece inicio, reproducción, pausa y fin. Al incorporar imágenes o abrir un proyecto, se preparan vídeos de caché en segundo plano, con una conversión simultánea como máximo. La imagen original permanece disponible si la conversión falla. La caché es temporal y no modifica los recursos de exportación.

## Revisión

Se revisaron la distribución, el transporte y la preparación de recursos. Se ajustó la referencia del catálogo de operaciones a los cuatro controles y se regeneró su documentación. Se actualizaron los temas timeline y getting-started.

La validación estricta de OpenSpec de los 33 elementos, la comprobación de ayuda, la sintaxis de Python y JavaScript y la revisión de espacios del diff resultaron correctas. La suite unitaria no se ejecutó. Queda pendiente comprobar en escritorio el tamaño de ventana, los controles y la continuidad visual durante la preparación de imágenes. La aceptación y el cierre siguen pendientes.

## Versión

Corrección compatible de nivel parche.

## Cierre de la candidata 1.3.0rc2

La persona confirmó el funcionamiento en escritorio y solicitó cerrar y publicar. Candidata aceptada fde3ed7009da4039440df85fe73f160d94c2f3a2b46e101333835468d4b43b2e. OpenSpec archivado en openspec/changes/archive/2026-12-28-vista-previa-cache. La suite completa pasó con 235 pruebas y OpenSpec estricto fue correcto.

La mejora de la caché del vídeo y de la continuidad de reproducción queda para una conversación nueva. Su alcance técnico se definirá en esa iteración.
