# Tareas

## 1. Proyecto y tiempos

- [x] 1.1 Modelar bloques y elementos de pista en fotogramas, con validación de límites, duración y solapamientos. Verificar los casos válidos e inválidos de `timeline-editor`.
- [x] 1.2 Implementar persistencia versión 2 y lectura de escenas versión 1 con migración segura. Verificar reapertura y conservación de referencias y tiempos de `project-management`.

## 2. Intercambio

- [x] 2.1 Definir el ejemplo JSON y el prompt reutilizable con instrucciones para la IA externa. Verificar que el ejemplo cumple el contrato de `content-exchange`.
- [x] 2.2 Importar bloques e imágenes desde una carpeta con validación de rutas e identificadores y referencias pendientes. Verificar importación válida, inválida y con imágenes ausentes de `content-exchange`.

## 3. Narración y montaje

- [x] 3.1 Generar WAV individuales y por lotes, actualizar duraciones iniciales y señalar audio desactualizado. Verificar éxito, fallo parcial y guion cambiado de `local-narration`.
- [x] 3.2 Renderizar pistas con huecos y recortes desde una instantánea. Verificar tiempos, silencio, negro y errores de `video-rendering`.
- [x] 3.3 Incorporar perfiles de vista previa y exportación final. Verificar dimensiones, códecs y separación de resultados de `video-rendering`.

## 4. Interfaz

- [x] 4.1 Crear visor, pistas, selección de guion y gestos de movimiento y ajuste con ratón. Verificar guardado y rechazo de tiempos inválidos de `timeline-editor`.
- [x] 4.2 Añadir vista y copia del prompt, importación de contrato y generación de voz por bloque o lote. Verificar los flujos de `content-exchange` y `local-narration`.
- [x] 4.3 Añadir Reload, indicador de cambios pendientes y exportación con resolución seleccionable. Verificar cambios durante el montaje y reproducción de `video-rendering`.
- [x] 4.4 Actualizar README y alcance funcional con el contrato, los perfiles y el uso de la línea de tiempo. Verificar ejemplos y comandos documentados.

## 5. Integración

- [x] 5.1 Comprobar el flujo completo de importación, narración, edición, vista previa, exportación y reapertura con las comprobaciones del proyecto y registrar los límites del entorno.
