# Usabilidad del editor

## Why

La información y las acciones del editor están dispersas. El usuario necesita reconocer qué falta y avanzar por el montaje sin configurar manualmente cada voz.

## What Changes

- Agrupar los datos de cada bloque y guiar el trabajo por pasos visibles.
- Elegir una voz según el idioma del guion y permitir cambiarla.
- Generar la narración pendiente al pulsar un bloque y mostrar su estado.
- Añadir zoom a la línea de tiempo y mostrar audio solo cuando exista.
- Renombrar la generación por lotes para indicar que se procesan narraciones pendientes.

## Capabilities

### New Capabilities
- `guided-editor`: navegación por pasos, información de bloques y escala temporal.

### Modified Capabilities
- `local-narration`: selección automática de voz y generación de narraciones pendientes.

## Impact

Interfaz NiceGUI, vista temporal, modelo de proyecto y selección de narración. Se conservan proyectos y audios existentes. No se añaden dependencias.
