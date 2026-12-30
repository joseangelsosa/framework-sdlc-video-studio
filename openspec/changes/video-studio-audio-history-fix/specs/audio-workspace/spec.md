## ADDED Requirements
### Requirement: Audio comprensible
El prototipo SHALL reproducir narración inteligible en español y música local, respetando niveles y búsqueda.

#### Scenario: Reproducir
- **WHEN** la persona reproduce y busca una posición
- **THEN** se oye la narración correspondiente y el cursor avanza

### Requirement: Visibilidad independiente
La visibilidad de Narración SHALL poder cambiarse mediante un ojo sin detener el reloj ni silenciar por sí misma la mezcla.

#### Scenario: Ocultar pistas
- **WHEN** se oculta Narración y se desactivan otras pistas
- **THEN** la reproducción y el cursor siguen avanzando hasta el final

### Requirement: Historial lateral
El historial SHALL permanecer visible a la derecha de las pistas en un panel compacto independiente del zoom.

#### Scenario: Cambiar distribución
- **WHEN** se modifica el zoom o el desplazamiento horizontal
- **THEN** el historial sigue a la derecha y conserva su ancho
