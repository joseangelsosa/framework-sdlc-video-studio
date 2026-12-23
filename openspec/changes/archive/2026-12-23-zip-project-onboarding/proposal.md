# Propuesta

## Motivo

El usuario recibió de su IA un ZIP con el JSON y las imágenes correctas. Crear el proyecto requiere actualmente separar los archivos y entender varias opciones de la interfaz.

## Cambios

- Permitir crear un proyecto directamente desde un ZIP en la pantalla inicial.
- Mostrar el prompt con instrucciones para devolver un ZIP con el contrato y sus imágenes.
- Validar el paquete antes de crear el proyecto y explicar los errores de contenido.
- Mantener disponibles las opciones de apertura e importación manual.

## Capacidades

### Nuevas

### Modificadas

- `content-exchange` incorpora la importación de paquetes ZIP.
- `project-management` incorpora la creación inicial desde un paquete.

## Impacto

Cambian el intercambio de contenido y la pantalla inicial. Se usan las herramientas ZIP de Python y los servicios de proyecto existentes.
