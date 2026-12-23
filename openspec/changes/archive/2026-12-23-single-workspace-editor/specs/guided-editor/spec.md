# Montaje en una vista

## MODIFIED Requirements

### Requirement: Pasos visibles
La aplicación SHALL mantener las pistas de montaje visibles en la vista principal y ofrecer abrir ZIP arriba a la izquierda y exportar arriba a la derecha.

#### Scenario: Proyecto recién importado
- **WHEN** se importa un ZIP o se abre un proyecto
- **THEN** se muestran las pistas y los controles de montaje en la misma vista

#### Scenario: Exportar
- **WHEN** se pulsa Exportar
- **THEN** se ofrecen la resolución y la exportación del proyecto activo

## ADDED Requirements

### Requirement: Edición en el montaje
La aplicación SHALL permitir editar el guion y generar la narración del bloque seleccionado junto a las pistas.

#### Scenario: Editar un bloque
- **WHEN** se selecciona un bloque y se modifica su guion
- **THEN** las pistas permanecen visibles y el texto se guarda en el bloque

#### Scenario: Sin proyecto
- **WHEN** se abre la aplicación sin proyecto
- **THEN** se muestra el espacio de montaje vacío con la opción de abrir ZIP
