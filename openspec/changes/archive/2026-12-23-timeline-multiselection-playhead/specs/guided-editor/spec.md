# Spec Delta

## ADDED Requirements

### Requirement: Selección múltiple de clips
La aplicación SHALL permitir añadir clips con Shift y clic y seleccionar por intersección al mantener Shift y arrastrar desde un hueco.

#### Scenario: Selección acumulada
- **WHEN** se pulsa Shift y se hace clic en otro clip
- **THEN** ambos clips quedan seleccionados

#### Scenario: Selección rectangular
- **WHEN** se mantiene Shift y el botón del ratón y se arrastra desde un hueco
- **THEN** el rectángulo añade los clips que intersecta y la selección permanece al soltar

#### Scenario: Limpiar selección
- **WHEN** se hace clic sin Shift en un hueco
- **THEN** se elimina la selección

### Requirement: Movimiento conjunto
La aplicación SHALL desplazar los clips seleccionados con el ratón o las flechas y conservar las distancias relativas.

#### Scenario: Movimiento válido
- **WHEN** se arrastra un clip seleccionado o se pulsa una flecha con el timeline enfocado
- **THEN** todos los clips seleccionados se desplazan el mismo número de fotogramas

#### Scenario: Movimiento inválido
- **WHEN** el desplazamiento produce tiempos negativos o solapamientos en una pista
- **THEN** se conservan los tiempos anteriores de todos los clips

### Requirement: Marca de inicio
La aplicación SHALL mostrar una línea vertical bajo el cursor y fijar una marca temporal al hacer clic en el timeline.

#### Scenario: Fijar y recuperar la marca
- **WHEN** se hace clic en una posición temporal y se reabre el proyecto
- **THEN** la marca aparece en el fotograma guardado sin iniciar la reproducción
