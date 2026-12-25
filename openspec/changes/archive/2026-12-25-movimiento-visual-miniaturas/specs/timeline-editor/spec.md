## ADDED Requirements
### Requirement: Recolocación de visuales
El editor SHALL permitir mover un visual entre otros, conservando su posición de destino cuando hay espacio y desplazando hacia la derecha los clips que colisionan y sus enlaces.
#### Scenario: Mover a un hueco
- **WHEN** se mueve una imagen a un hueco suficiente entre vídeo e imagen
- **THEN** se coloca en el destino sin desplazar los clips anteriores
#### Scenario: Colisión en el destino
- **WHEN** el destino alcanza otro visual
- **THEN** se ajusta al borde cercano y se empujan los clips posteriores necesarios con sus enlaces
