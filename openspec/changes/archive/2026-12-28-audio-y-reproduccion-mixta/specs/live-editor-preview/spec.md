## ADDED Requirements

### Requirement: Reproducción mixta sincronizada y recuperable
El visor SHALL sincronizar las pistas activas con el reloj de audio y recuperar búsquedas de vídeo bloqueadas con una copia del intervalo utilizado.

#### Scenario: Transición de vídeo con audio a narración
- **WHEN** la reproducción cruza una frontera entre vídeo con audio y vídeo con narración
- **THEN** el visor continúa con las pistas activas y sus ganancias sin duplicar audio

#### Scenario: Búsqueda bloqueada
- **WHEN** un vídeo no termina de buscar su posición de origen
- **THEN** el visor intenta una copia ligera del intervalo y comunica un fallo si tampoco puede prepararla

#### Scenario: Audio no disponible
- **WHEN** el navegador rechaza iniciar el audio o un recurso no se puede preparar
- **THEN** el visor comunica el problema y permite reintentar o navegar
