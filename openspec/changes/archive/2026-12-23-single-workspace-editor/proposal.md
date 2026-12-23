# Montaje en una sola vista

## Why

Separar narración y montaje obliga a cambiar de pantalla para editar un guion y generar su audio. El montaje debe permanecer visible durante esas operaciones.

## What Changes

- Mostrar siempre las pistas en la vista principal.
- Editar el guion y generar su narración desde los detalles del bloque seleccionado.
- Abrir ZIP desde la esquina superior izquierda y exportar desde la derecha.
- Mantener la vista previa y las opciones de proyecto accesibles desde el montaje.

## Capabilities

### New Capabilities
Ninguna.

### Modified Capabilities
- `guided-editor`: sustituir los pasos separados por una vista de montaje.
- `local-narration`: seleccionar un bloque permite editarlo antes de generar.

## Impact

Interfaz local y documentación. Se mantienen los proyectos y el motor de montaje.
