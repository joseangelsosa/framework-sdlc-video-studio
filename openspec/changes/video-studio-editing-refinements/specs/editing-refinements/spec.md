## ADDED Requirements
### Requirement: Espacio y historial
El prototipo SHALL mantener el historial debajo de las pistas con altura estable y orden explícito de inicio a actual. El zoom SHALL situarse junto al título y los fps y modificar solo la escala temporal.

#### Scenario: Cambiar zoom
- **WHEN** se modifica el zoom
- **THEN** cambian las anchuras temporales y se conserva la altura del historial

### Requirement: Edición temporal
El final automático SHALL seguir la duración actual. Mover clips individualmente o vinculados SHALL permitir insertar antes de otros desplazando los afectados sin solapamientos.

#### Scenario: Recortar e insertar
- **WHEN** se recorta el último bloque y se activa intervalo automático o se inserta un bloque antes de otro
- **THEN** el final refleja el montaje y las posiciones y vínculos permanecen coherentes y reversibles

### Requirement: Reproducción local
La vista previa SHALL reproducir muestras locales sincronizadas y respetar los controles de volumen y silencio.

#### Scenario: Reproducir y buscar
- **WHEN** se reproduce, pausa o busca una posición
- **THEN** el audio sigue el cursor sin continuar tras pausar

### Requirement: Controles visuales
El prototipo SHALL ofrecer colores independientes y contrastantes por defecto, barras de tamaño, opacidad y volumen, y dos extremos visuales sobre la forma de onda para cada frase.

#### Scenario: Editar subtítulos
- **WHEN** se ajustan colores, barras o extremos
- **THEN** la muestra refleja el borrador y los intervalos conservan límites válidos

#### Scenario: Cancelar
- **WHEN** se cancela un modal
- **THEN** no cambian los valores guardados
