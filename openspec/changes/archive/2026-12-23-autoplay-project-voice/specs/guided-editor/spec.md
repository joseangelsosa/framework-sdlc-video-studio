## MODIFIED Requirements

### Requirement: Vista previa de imágenes
La aplicación SHALL mostrar la imagen del bloque seleccionado mientras no haya un vídeo de ejemplo actualizado y mostrar el vídeo generado cuando esté disponible. La nueva vista previa SHALL solicitar reproducción automática al finalizar correctamente, sin un clic adicional. Si el navegador impide la reproducción con sonido, se intentará reproducir silenciada y se informará.

#### Scenario: Imagen antes del vídeo
- **WHEN** se selecciona una imagen sin vista previa de vídeo actualizada
- **THEN** la vista previa muestra esa imagen

#### Scenario: Reproducción automática
- **WHEN** termina correctamente una nueva vista previa del montaje actual
- **THEN** se solicita autoplay una sola vez, conservando los controles de reproducción

#### Scenario: Vista previa cancelada o refresco posterior
- **WHEN** se cancela la generación o se refresca el visor sin generar otra vista previa
- **THEN** no se inicia automáticamente otra reproducción
