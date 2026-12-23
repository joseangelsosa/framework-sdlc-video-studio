## ADDED Requirements

### Requirement: Barra de marcas de vídeo
El editor SHALL mostrar las acciones de inicio, fin y ajuste automático mediante iconos sobre las pistas, con descripciones accesibles.

#### Scenario: Marcar límites
- **WHEN** se pulsa el icono de inicio o fin
- **THEN** se aplica la marca correspondiente al cursor y se conserva el intervalo

#### Scenario: Ajuste automático
- **WHEN** se pulsa el icono de ajuste automático
- **THEN** el intervalo vuelve a seguir los clips de imagen y voz

#### Scenario: Descripción de acciones
- **WHEN** el puntero permanece sobre un icono
- **THEN** aparece su descripción y el control dispone de nombre accesible
