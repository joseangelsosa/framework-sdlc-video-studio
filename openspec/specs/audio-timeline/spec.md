# audio-timeline Specification

## Purpose
Permite visualizar el audio y delimitar el vídeo y su música desde el editor.

## Requirements

### Requirement: Ondas y límite del audio
El editor SHALL mostrar las ondas reales de voz y música y una guía del final disponible al redimensionar.

#### Scenario: Ampliar audio
- **WHEN** se amplía un clip de voz o música
- **THEN** la guía señala el final del archivo fuente considerando el recorte

#### Scenario: Audio no disponible
- **WHEN** no se puede leer el archivo
- **THEN** el editor sigue funcionando sin inventar una onda

### Requirement: Intervalo de vídeo
El editor SHALL permitir fijar y guardar marcas de inicio y fin diferenciadas y exportar el intervalo elegido.

#### Scenario: Marcar intervalo
- **WHEN** se fijan las marcas y se reabre el proyecto
- **THEN** se recuperan y la exportación abarca ese intervalo

#### Scenario: Intervalo inválido
- **WHEN** el inicio alcanza o supera el fin
- **THEN** se conserva el intervalo anterior

#### Scenario: Sin marcas
- **WHEN** no se han definido límites
- **THEN** se utiliza todo el montaje

### Requirement: Fade musical
La exportación SHALL atenuar la música durante los últimos dos segundos del vídeo cuando esté presente.

#### Scenario: Vídeo corto
- **WHEN** el intervalo dura menos de dos segundos
- **THEN** el fade se limita a su duración

### Requirement: Música de Pixabay
El selector SHALL ofrecer el catálogo JSON, muestras, un enlace de búsqueda en otra pestaña y entrada de URLs de pistas de Pixabay.

#### Scenario: Elegir pista
- **WHEN** se confirma una pista del catálogo o una URL válida
- **THEN** se guarda el audio con su procedencia

#### Scenario: URL inválida o descarga fallida
- **WHEN** la URL pertenece a otro dominio o no se obtiene audio válido
- **THEN** se comunica el error y se conserva la música anterior
