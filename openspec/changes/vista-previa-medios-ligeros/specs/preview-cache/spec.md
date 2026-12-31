## ADDED Requirements
### Requirement: Miniaturas ligeras en el montaje
El editor SHALL mostrar imágenes reducidas y fotogramas estáticos de vídeo en la pista.
#### Scenario: Vídeo en la pista
- **WHEN** se abre un montaje con vídeos
- **THEN** la pista solicita miniaturas estáticas y el visor conserva la reproducción del vídeo
#### Scenario: Recurso ausente
- **WHEN** no se puede generar una miniatura
- **THEN** la pista conserva su etiqueta sin solicitar el vídeo como imagen

### Requirement: Continuidad del audio
El visor SHALL preparar los audios próximos y sincronizarlos con el cursor.
#### Scenario: Cambio de bloque
- **WHEN** la reproducción atraviesa una frontera de audio
- **THEN** se reproduce el siguiente audio desde su desplazamiento
#### Scenario: Audio incompatible
- **WHEN** el navegador no puede leer un audio
- **THEN** se intenta preparar una copia compatible y se informa de un fallo
