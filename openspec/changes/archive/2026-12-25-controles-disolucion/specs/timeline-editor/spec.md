## ADDED Requirements
### Requirement: Controles y estado de disolución
La barra SHALL ofrecer Dividir, Disolución y Añadir bloque mediante iconos con nombres accesibles y ayuda al pasar el puntero. Cada frontera visual contigua SHALL indicar su estado de disolución y permitir alternarlo.

#### Scenario: Controles de barra
- **WHEN** se pasa el puntero sobre uno de los tres iconos
- **THEN** se muestra el nombre de la acción y se conserva su disponibilidad según el proyecto

#### Scenario: Alternar frontera
- **WHEN** se pulsa el indicador de una frontera contigua o Disolución con el visual derecho seleccionado
- **THEN** cambia la preferencia de esa pareja y se informa del estado

#### Scenario: Sin frontera
- **WHEN** se pulsa Disolución sin un visual derecho válido ni el cursor en una frontera
- **THEN** se explica cómo seleccionar una frontera y no se modifica el montaje
