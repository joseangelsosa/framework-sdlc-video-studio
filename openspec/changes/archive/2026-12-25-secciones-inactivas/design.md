# Design
Se conserva la disposición del editor. Las secciones sin proyecto usan una apariencia atenuada y sus controles permanecen desactivados. Montaje muestra pistas vacías sin aceptar gestos ni archivos. Al activar un proyecto se recuperan controles, pistas y acciones normales.

## Patrones de diseño
Se mantiene la separación existente entre estado de sesión y presentación. El estado de proyecto determina la disponibilidad de los componentes. No se modifica la lógica de montaje.
