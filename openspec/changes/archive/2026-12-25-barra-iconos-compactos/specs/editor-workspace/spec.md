## ADDED Requirements
### Requirement: Barra de montaje con iconos compactos
La barra SHALL mostrar las acciones mediante iconos pequeños sin texto visible, con nombres accesibles y ayuda al pasar el puntero.

#### Scenario: Presentación compacta
- **WHEN** se muestra Montaje
- **THEN** los botones de acción tienen el tamaño de los controles de pista y no muestran texto visible

#### Scenario: Identificar y usar acciones
- **WHEN** se pasa el puntero sobre un icono o se activa
- **THEN** se identifica su nombre y se conserva la acción y su disponibilidad según el proyecto
