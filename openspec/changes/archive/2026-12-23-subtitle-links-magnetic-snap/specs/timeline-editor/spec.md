## ADDED Requirements

### Requirement: Ajuste magnético de fronteras
La aplicación SHALL sugerir una frontera vertical al mover clips o arrastrar cualquiera de sus límites a una frontera cercana de otro elemento visible. Usará una tolerancia de ocho píxeles limitada a uno a seis fotogramas, elegirá una coincidencia válida y aplicará el fotograma exacto al soltar. La guía será temporal y el movimiento preservará las reglas de enlaces, empuje, duración y no solapamiento.

#### Scenario: Mover grupo cerca de otra frontera
- **WHEN** se desplaza un clip o selección enlazada cerca del inicio o fin de otro clip visible
- **THEN** se indica la frontera y se alinean los bordes al soltar conservando las distancias relativas

#### Scenario: Ajustar bordes izquierda y derecha
- **WHEN** se arrastra cualquiera de los bordes de un clip cerca de una frontera de otro elemento
- **THEN** se muestra una guía y el límite coincide exactamente al soltar

#### Scenario: Alejar o cancelar el gesto
- **WHEN** el puntero se aleja de la tolerancia o se cancela el gesto
- **THEN** se oculta la guía y se conserva la posición sin ajuste o la posición original según corresponda

#### Scenario: Frontera incompatible
- **WHEN** el ajuste crearía un solapamiento irresoluble o modificaría su propia frontera de destino
- **THEN** no se sugiere ese ajuste y se mantienen las restricciones existentes
