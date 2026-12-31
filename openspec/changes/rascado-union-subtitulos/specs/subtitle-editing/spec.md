## ADDED Requirements
### Requirement: Recorrido de la regla
La regla SHALL permitir elegir una posición mediante clic o arrastre y actualizar la vista previa en pausa sin emitir audio.
#### Scenario: Clic y arrastre en pausa
- **WHEN** la persona pulsa un número y arrastra sobre la regla
- **THEN** el cursor y la vista previa siguen la posición sin reproducir audio

### Requirement: División y unión de frases
El editor SHALL dividir el texto de una frase al pulsar S dentro de ella y permitir unirla magnéticamente a la anterior.
#### Scenario: División de texto
- **WHEN** se divide una frase desde su interior
- **THEN** cada parte contiene su porción de texto sin duplicación
#### Scenario: Unión magnética
- **WHEN** una frase se arrastra hasta la anterior
- **THEN** la frase anterior contiene ambos textos en orden y cubre el intervalo unido
#### Scenario: Unión entre escenas
- **WHEN** se unen frases de escenas contiguas
- **THEN** la vista previa, la exportación y el proyecto reabierto conservan una sola frase
#### Scenario: Deshacer
- **WHEN** se deshace una división o unión
- **THEN** se recuperan los textos y tiempos anteriores
