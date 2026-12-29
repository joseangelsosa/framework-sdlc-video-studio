# captura-pantalla Specification

## Purpose
Incorporar imágenes y vídeos de una superficie compartida a la pista visual mediante captura rápida y selección de regiones.

## Requirements

### Requirement: Captura de una región
La barra de Montaje SHALL ofrecer captura rápida con imagen seleccionada inicialmente y vídeo sin audio.
#### Scenario: Imagen
- **WHEN** la persona comparte una superficie y suelta un rectángulo válido
- **THEN** se cierra la selección y se inserta automáticamente una imagen de dos segundos en la pista visual
#### Scenario: Imagen de ventana
- **WHEN** se comparte una ventana en modo imagen
- **THEN** se captura e inserta la ventana completa sin seleccionar otra región

#### Scenario: Vídeo
- **WHEN** se comparte una superficie completa en modo vídeo
- **THEN** comienza inmediatamente la grabación de toda la superficie y Detener inserta el vídeo sin audio
#### Scenario: Vídeo parcial
- **WHEN** se comparte una superficie para vídeo parcial
- **THEN** se muestra un marco con cuatro esquinas ajustables y la grabación empieza solo al confirmar la región

#### Scenario: Cancelación
- **WHEN** se cancela el permiso o la selección, o se pierde la superficie antes de completar
- **THEN** se liberan los recursos y no se inserta ningún clip

### Requirement: Colocación y persistencia
La aplicación SHALL colocar la captura cerca del cursor temporal y conservarla mediante el guardado habitual.
#### Scenario: Hueco o visual
- **WHEN** se inserta en un hueco o sobre un visual
- **THEN** se usa el fotograma del hueco o la frontera más próxima del visual y se desplazan los clips que colisionan con sus enlaces
#### Scenario: Error
- **WHEN** falla la captura, la carga o la validación
- **THEN** se comunica el error y se conserva el montaje anterior
