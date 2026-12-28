## ADDED Requirements
### Requirement: Transiciones con audio de vídeo
El visor SHALL atravesar imágenes y vídeos con audio activado o desactivado sin detenerse por la preparación de un recurso disponible. El audio de vídeo SHALL respetar el recorte de fuente y el volumen.

#### Scenario: Imagen a vídeo con audio
- **WHEN** la reproducción pasa de una imagen a un vídeo con audio activo y recortado
- **THEN** el visor muestra el vídeo y reproduce el intervalo de audio correspondiente sin duplicarlo

#### Scenario: Vídeo sin audio a imagen
- **WHEN** un vídeo tiene el audio desactivado o carece de pista y le sigue una imagen
- **THEN** el visor continúa con las demás pistas activas sin solicitar audio inexistente

#### Scenario: Error durante una transición
- **WHEN** falla un recurso necesario o el navegador rechaza reproducir vídeo silenciado
- **THEN** el visor intenta una recuperación compatible o identifica el recurso afectado y permite navegar
