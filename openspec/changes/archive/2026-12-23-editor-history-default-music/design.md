# Diseño

## Contexto

Los clips tienen tiempos propios y enlaces entre escenas. La música se incorpora desde archivos locales.

## Objetivos

Conservar los tiempos al borrar y ofrecer una historia limitada durante la sesión. No se modificará el formato de exportación.

## Decisiones

- Guardar estados de edición en memoria con un cursor y un máximo de diez acciones. Conservar los archivos referenciados para restaurarlos.
- Borrar únicamente los clips seleccionados y limpiar los enlaces que ya no correspondan.
- Incluir el audio inicial en media y copiarlo al proyecto. El modal enlaza las recomendaciones y recibe archivos locales validados.
- Reservar una columna para el historial junto al área desplazable de pistas.

## Riesgos

- Pixabay puede bloquear solicitudes automáticas. La descarga se realiza desde el navegador del usuario.
- Las copias completas consumen memoria. Limitar su número y evitar copiar archivos multimedia.
