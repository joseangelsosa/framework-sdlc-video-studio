## Why

Los subtítulos siguen la narración automáticamente y no tienen enlace editable; al mover o ampliar clips es difícil ajustar visualmente las fronteras de elementos a un fotograma común.

## What Changes

- Enlace independiente voz-subtítulos inicialmente activo, con grupo seleccionable y posición editable. Desvincularlo separa el movimiento; los recortes siguen sincronizados con la narración.
- Guía vertical y ajuste magnético al mover clips o arrastrar sus límites izquierdo o derecho cerca de los bordes de otros elementos visibles.
- Persistencia de enlaces y desplazamientos, integración con historial, renderizado y proyectos anteriores.
- Subtítulos activos por defecto y botón de activación independiente de música, con estado persistente.

## Capabilities

### Modified Capabilities
- `voice-subtitles`: desplazamiento independiente y recortes asociados al audio fuente.
- `timeline-editor`: ajuste a fronteras en movimientos y recortes.
- `guided-editor`: enlace de voz y subtítulos, selección, historial y activación de música.
- `subtitle-track-controls`: activar los subtítulos por defecto.

## Impact

Clips y subtítulos, solver Python y JavaScript, interfaz de pistas, guardado de proyecto, catálogo, ayuda y pruebas.
