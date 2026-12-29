# track-control-layout Specification

## Purpose
Mantener las tarjetas de audio compactas y alinear los nombres y acciones de las pistas.

## Requirements

### Requirement: Tarjetas de audio compactas
El panel Proyecto SHALL mostrar tarjetas cuadradas y agrupar los niveles de audio.
#### Scenario: Primera fila
- **WHEN** hay espacio para cuatro tarjetas
- **THEN** Guardar, Música, Volúmenes y Voz aparecen en la primera fila con dimensiones iguales
#### Scenario: Ajustar niveles
- **WHEN** se abre Volúmenes y se guardan niveles válidos
- **THEN** se actualizan voz, música y audio de vídeo y se conserva la opción de cancelar
#### Scenario: Espacio reducido
- **WHEN** disminuye el ancho del panel
- **THEN** las tarjetas se redistribuyen sin perder sus proporciones ni acciones

### Requirement: Cabeceras de pista alineadas
La aplicación SHALL alinear los nombres a la izquierda y las acciones de pista a la derecha en posiciones estables.
#### Scenario: Acciones de pista
- **WHEN** las pistas tienen distintas cantidades de acciones
- **THEN** sus nombres empiezan en la misma columna y las acciones ocupan posiciones alineadas
#### Scenario: Geometría del montaje
- **WHEN** se mueve el cursor o un clip con desplazamiento horizontal
- **THEN** las marcas y gestos mantienen el origen de la pista tras la cabecera
