## Why

El gateway corporativo responde a las conversaciones y devuelve llamadas a funciones. Su ruta configurada de contenedores devuelve HTTP 404. Las peticiones de imagen probadas devolvieron texto o HTTP 400. Una prueba independiente recibió la descripción de una ilustración en una llamada a función, la convirtió a PNG con Python y validó el ZIP resultante con el importador de Video Studio.

## What Changes

Añadir **Generar ZIP con ilustraciones** al chat de creación desde imágenes y guion cuando se usa una conexión corporativa. Tras la conversación, el modelo entrega el guion y una descripción estructurada de cada ilustración. Video Studio rasteriza las ilustraciones y crea, valida y ofrece el ZIP desde la aplicación. La interfaz explica el estilo gráfico del modo y mantiene accesible el recorrido de generación remota para conexiones que lo admitan.

## Capabilities

### New Capabilities
- corporate-api-connection

### Modified Capabilities

Ninguna capacidad archivada. El delta de este cambio activo amplía la conexión corporativa. La creación manual, el acceso directo, el contrato de importación versión 2 y el montaje conservan su compatibilidad.

## Impact

SemVer menor por añadir un modo compatible. Afecta al chat de creación, al adaptador corporativo, a la preparación del paquete y a la ayuda. Quedan fuera la edición de grabaciones, la generación de voz o vídeo, la introducción de otro proveedor y la ampliación del contrato ZIP.
