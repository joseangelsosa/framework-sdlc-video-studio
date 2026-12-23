# Spec Delta

## ADDED Requirements

### Requirement: Enlace magnético
La aplicación SHALL enlazar inicialmente la imagen y la voz de cada bloque y mostrar un símbolo que permita cambiar el enlace.

#### Scenario: Mover un clip enlazado
- **WHEN** se mueve la imagen o la voz de un bloque enlazado
- **THEN** ambos clips se desplazan la misma cantidad sin exigir seleccionarlos juntos

#### Scenario: Romper y recuperar el enlace
- **WHEN** se pulsa el símbolo de enlace
- **THEN** el bloque alterna entre movimiento independiente y conjunto y conserva el estado al reabrir

#### Scenario: Movimiento incompatible
- **WHEN** el movimiento enlazado produce un solapamiento
- **THEN** se conservan las posiciones anteriores de ambos clips

### Requirement: Selección de música
La aplicación SHALL mostrar una tercera pista de música y permitir escuchar muestras de 20 segundos de opciones de Pixabay antes de descargar la elegida.

#### Scenario: Elegir música
- **WHEN** se escucha una muestra y se confirma una opción
- **THEN** se descarga el original al proyecto y aparece en la pista de música con su procedencia

#### Scenario: Descarga fallida
- **WHEN** Pixabay no responde o el archivo no contiene audio válido
- **THEN** se informa del error y se conserva la música anterior

### Requirement: Volúmenes independientes
La aplicación SHALL ofrecer controles de volumen para voz y música con valores iniciales de 100% y 20% respectivamente.

#### Scenario: Guardar niveles
- **WHEN** se cambian los niveles y se reabre el proyecto
- **THEN** se recuperan los valores guardados
