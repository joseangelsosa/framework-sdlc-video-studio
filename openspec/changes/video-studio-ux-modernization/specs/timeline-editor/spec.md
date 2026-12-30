## MODIFIED Requirements
### Requirement: Pistas visuales
La línea temporal SHALL mostrar pistas diferenciadas, miniaturas de recursos, ondas derivadas del audio y estados de selección y vínculo. SHALL conservar posiciones en fotogramas y reglas de edición vigentes.

#### Scenario: Editar un bloque
- **WHEN** la persona selecciona, mueve o recorta un bloque
- **THEN** la representación y el inspector reflejan el cambio con precisión de fotograma y respetan las restricciones existentes

#### Scenario: Proyecto organizado
- **WHEN** se abre un proyecto con bloques temporizados
- **THEN** cada elemento aparece en su pista en su posición y con su duración

#### Scenario: Navegar
- **WHEN** la persona cambia el zoom o desplaza la línea temporal
- **THEN** la regla, los marcadores y el cursor conservan sus posiciones temporales

#### Scenario: Compatibilidad
- **WHEN** se abre un proyecto anterior y se exporta
- **THEN** al editar, guardar, reabrir y exportar se conservan posiciones, recursos, sincronización, formatos y resultado del motor existente
