## Flujo propuesto

1. Video Studio reutiliza el generador del prompt y el perfil seleccionado, incluido el contrato ZIP. En Crear vídeo desde imágenes y guion, la persona aporta manualmente el contexto como texto o archivos y elige qué materiales desea enviar.
2. Video Studio inicia o continúa una conversación API. Presenta las preguntas y permite responder en el mismo hilo. Una preparación nueva inicia su propio hilo con el contexto que aporta la persona. Cambiar la conexión separa conversaciones y adjuntos.
3. La IA genera el ZIP conforme al contrato actual. El adaptador recupera el archivo real a partir de la referencia devuelta por la API. Video Studio lo conserva como descarga y presenta la acción de cargarlo con el importador vigente. Una respuesta textual, un archivo que no se puede recuperar o un paquete incompleto mantienen disponible el chat para pedir una corrección.
4. El importador de imágenes valida el ZIP con `AIDT_Video.json` v2 y los archivos referenciados. El modo manual usa sus entradas actuales.

## Prueba de viabilidad

- Probar Responses con una clave autorizada y un contexto de ejemplo. Validar al menos un intercambio de preguntas, el mantenimiento del hilo y la recuperación de un ZIP real con el contrato completo. Code Interpreter puede crear archivos y la API documenta la descarga mediante identificadores del contenedor. Confirmar disponibilidad, límites y permisos en el proyecto elegido.
- Probar por separado la generación de imágenes desde el contexto y su inclusión efectiva en el ZIP producido por la IA. La herramienta de generación de imágenes devuelve datos de imagen y el empaquetado usa archivos del contenedor. Si hace falta trasladar las imágenes entre ambas, probar esa transferencia como parte del piloto. La entrega exigida sigue siendo el ZIP creado por la IA.
- Probar con texto y archivos aportados en el asistente. Verificar que todo el recorrido, desde enviar el prompt hasta cargar el ZIP, se completa en Video Studio.

## Patrones de diseño

Adaptador de la API para enviar mensajes, continuar el hilo y descargar un artefacto. El asistente NiceGUI presenta preguntas y archivos. Los importadores actuales siguen siendo la autoridad de validación. Un doble del adaptador permite probar varios turnos y entregar el mismo ZIP de prueba al importador actual.

## Operación

Usar la clave desde Python y excluirla de preferencias persistentes, registros, ZIP y navegador. Mostrar qué conexión y qué adjuntos se compartirán. Confirmar ciclo de archivos y retención con el proyecto personal o corporativo. Evitar reutilizar adjuntos o respuestas de una preparación anterior cuando cambien el perfil o el original.

La complejidad es media para el asistente con imágenes y guion, pendiente de verificar el recorrido completo hasta el archivo de salida. Los resultados del piloto permiten estimar el esfuerzo de la primera entrega.

## Fuentes

- [Estado de las conversaciones en la API](https://developers.openai.com/api/docs/guides/conversation-state)
- [Creación y descarga de archivos con Code Interpreter](https://developers.openai.com/api/docs/guides/tools-code-interpreter)
- [Generación de imágenes desde Responses](https://developers.openai.com/api/docs/guides/tools-image-generation)
- [Controles de datos de la API](https://developers.openai.com/api/docs/guides/your-data)
