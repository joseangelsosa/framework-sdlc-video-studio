## ADDED Requirements
### Requirement: Texto sin duplicación
El editor SHALL conservar el texto una sola vez al dividir o unir frases.
#### Scenario: División y unión
- **WHEN** se divide una frase y se une de nuevo
- **THEN** se recupera el texto original sin duplicaciones
#### Scenario: Fragmentos antiguos
- **WHEN** dos fragmentos consecutivos proceden de la misma frase fuente duplicada
- **THEN** la unión conserva una sola copia del texto

### Requirement: Posición independiente
El editor SHALL permitir mover una frase cuando sus subtítulos están desvinculados de la narración.
#### Scenario: Mover fuera del audio
- **WHEN** se desvincula y arrastra una frase fuera del intervalo de voz
- **THEN** la frase cambia de posición sin mover la narración
#### Scenario: Persistencia y límites
- **WHEN** se guarda, reabre o deshace el movimiento
- **THEN** se conservan tiempos y texto sin solapamientos y la vista previa coincide con la exportación
