## ADDED Requirements
### Requirement: Preparación de sesiones reutilizable
La aplicación SHALL conservar la identidad de la grabación al cambiar el perfil y permitir preparar nuevas instrucciones sobre ella.
#### Scenario: Cambiar de perfil
- **WHEN** la persona elige otro perfil después de compartir el vídeo
- **THEN** el nuevo prompt conserva el identificador y los tiempos de la misma grabación
