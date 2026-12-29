## ADDED Requirements

### Requirement: Conversación de creación con la IA

Video Studio SHALL enviar el prompt que genera el asistente a la conexión configurada y permitir contestar las preguntas en la misma conversación API.

#### Scenario: Aportar contexto desde el asistente
- **WHEN** la persona aporta texto o archivos y confirma el envío
- **THEN** la conversación recibe el prompt y los materiales seleccionados, y las respuestas de la persona continúan el mismo hilo con los materiales disponibles

#### Scenario: Conexión sin acceso
- **WHEN** falta la clave o la conexión carece del permiso requerido
- **THEN** la persona recibe información del problema y puede usar el recorrido manual

### Requirement: Descarga y carga del ZIP devuelto por la IA

Video Studio SHALL recuperar el ZIP generado por la IA y permitir descargarlo y cargarlo por la ruta existente del asistente.

#### Scenario: La IA devuelve un ZIP válido
- **WHEN** la persona termina sus aclaraciones y la IA entrega un ZIP válido
- **THEN** Video Studio recupera ese mismo archivo, lo ofrece para descarga y permite cargarlo con el importador habitual

#### Scenario: No hay ZIP válido
- **WHEN** la respuesta contiene solo texto, el archivo no se puede descargar, no supera la validación del importador o la persona cancela la preparación
- **THEN** la aplicación comunica el motivo, conserva la preparación y el proyecto abierto, y permite pedir la corrección del paquete
