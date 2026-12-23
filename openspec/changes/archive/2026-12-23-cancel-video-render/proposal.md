## Why

Una vista previa o exportación prolongada mantiene el editor ocupado sin ofrecer una forma de detener el procesamiento.

## What Changes

- Botón Cancelar en la barra inferior durante vista previa y exportación.
- Detención del proceso de render activo y salida cooperativa de las fases de preparación; descarte de resultados incompletos.
- Mensaje persistente de cancelación y recuperación del editor cuando termine la limpieza.

## Capabilities

### Modified Capabilities
- `operation-progress`: control de cancelación de renders y conservación de resultados previos.

## Impact

Control de procesos de FFmpeg/FFprobe, escritura de subtítulos, gestión de operación en NiceGUI, catálogo de acciones, ayuda y pruebas.
