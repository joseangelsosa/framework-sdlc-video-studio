# Distribución de controles del editor

## Why

Los controles de audio ocupan espacio permanente y la cabecera distribuye la información entre zonas poco claras. La edición necesita acceso directo a las acciones y descripciones rápidas.

## What Changes

- Organizar la parte superior en Nuevo proyecto, Proyecto y Vista previa.
- Mantener Abrir ZIP y mostrar Editar vídeo deshabilitado hasta su futura implementación.
- Activar los controles del proyecto cuando se carga un proyecto compatible.
- Situar los botones de volumen y de añadir música junto a sus pistas.
- Sustituir la barra de zoom por botones discretos de lupa.
- Mantener Añadir bloque y Reintentar pendientes en la barra de Montaje.
- Mostrar las descripciones de botones en un máximo de 500 ms.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `editor-workspace`: distribución de la cabecera y acciones de salida.
- `guided-editor`: controles de montaje, audio y descripciones.

## Impact

Interfaz NiceGUI, vista de pistas, pruebas y documentación funcional. Se conservan el formato del proyecto y las funciones de importación y renderizado.
