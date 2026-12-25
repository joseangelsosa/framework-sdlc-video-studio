## ADDED Requirements
### Requirement: Navegación durante edición
El editor SHALL permitir reducir la escala hasta un píxel por segundo y desplazar gradualmente la vista al arrastrar un clip cerca de los bordes horizontales.
#### Scenario: Zoom lejano
- **WHEN** se reduce repetidamente el zoom
- **THEN** se alcanza la escala mínima y se conserva al guardar y abrir
#### Scenario: Arrastre al borde
- **WHEN** se mantiene un clip arrastrado cerca del borde izquierdo o derecho
- **THEN** la vista se desplaza hacia ese lado y el destino del clip se actualiza
### Requirement: Aviso de enlace bloqueante
El editor SHALL explicar en la barra de operaciones cuando un enlace magnético impida mover un visual e indicar que se puede desactivar.
#### Scenario: Movimiento bloqueado
- **WHEN** se intenta mover una imagen o vídeo y los enlaces impiden el movimiento
- **THEN** se conserva el montaje y la barra indica cómo desactivar el enlace
