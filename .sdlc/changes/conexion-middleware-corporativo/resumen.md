# Conexión con middleware corporativo

El asistente de imágenes y guion permite elegir acceso directo o middleware. La conexión corporativa recibe URL base, rutas de Responses y contenedores, cabecera, prefijo Bearer, clave y modelo. La clave permanece en memoria durante la conversación. El adaptador valida URLs y rutas y bloquea redirecciones.

Las comprobaciones de unidades y OpenSpec pasan con el entorno del proyecto. Las pruebas simulan el middleware. La compatibilidad real depende de que el gateway exponga Responses, image_generation y contenedores y archivos compatibles con OpenAI. Si utiliza otro contrato, se necesitan sus especificaciones para añadir un adaptador.

Queda pendiente verificar el recorrido con el gateway corporativo autorizado y revisar la interfaz antes del cierre.

## Resultado de la prueba con el gateway real

La conexión instalada respondió HTTP 200 para texto. La generación nativa a través de Responses devolvió solo texto sin selección forzada y HTTP 400 `invalid_request` al forzar la herramienta con cada uno de los tres modelos configurados. La ruta de contenedores configurada y la ruta compatible de imágenes probada en la misma base devolvieron HTTP 404. La opción de imagen con modelo explícito también se probó. Sin selección forzada respondió solo texto. Con selección forzada devolvió HTTP 400.

Con el primer modelo configurado, una petición sintética devolvió una llamada a función con doce formas, un título y un guion. El prototipo local produjo un PNG de 640 × 360 y un ZIP con `AIDT_Video.json` validado por `read_package`. También se verificó la entrega a Responses del resultado de la función con HTTP 200. La prueba se realizó fuera de la interfaz y cubrió una escena. No se incorporaron a OpenSpec valores de configuración, credenciales ni contenido corporativo.

## Hito para Luna

Se amplía el cambio activo `conexion-middleware-corporativo` porque su diseño anterior exigía contenedores y generación nativa para el recorrido corporativo. Se propone un modo adicional de ilustraciones geométricas generado por una función del cliente, con ZIP local y formato de intercambio v2. La elección es explícita. El acceso directo, el modo remoto corporativo y la importación manual siguen disponibles. SemVer menor.

Las tareas de OpenSpec detallan la implementación. Luna debe empezar comprobando `refinement --require-review` y la referencia de ayuda. Después deberá acreditar el caso multiescena desde la interfaz, ejecutar las comprobaciones del proyecto y presentar la candidata para aceptación. El alcance de este turno es el plan.

## Resultado de planificación

La revisión funcional delegada quedó sin dudas. Se incorporaron sus recomendaciones en el escenario de cambio de modelo o conversación y en el piloto de cortinillas con un PNG compartido. La validación estricta de OpenSpec pasó con 43 elementos y el refinamiento quedó listo con huella `9ec2aa30faeb58072163c5bfd737a8713daadda0f36b35e9852ed4d51f036629`. Queda pendiente la implementación de Luna y la aceptación de una candidata.
