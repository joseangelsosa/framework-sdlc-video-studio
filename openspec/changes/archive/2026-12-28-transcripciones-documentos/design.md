# Diseño

La interfaz recibe el archivo en el paso de preparación para IA. Un módulo convierte el documento a texto. El VTT conserva sus tiempos. DOCX se lee con la biblioteca estándar y DOC usa textutil o antiword cuando están disponibles. El texto se incorpora al prompt como referencia. Cambiar la transcripción invalida la respuesta anterior.

## Patrones de diseño
Separar la lectura de documentos de la interfaz y reutilizar el contrato del prompt de sesión.
