## ADDED Requirements
### Requirement: Interfaz versionada de la rama
El módulo nuevo SHALL servir los recursos visuales de la rama sin modificar sus controles.

#### Scenario: Arranque local
- **WHEN** se inicia video_studio.ui_rama
- **THEN** el servidor local entrega la interfaz de la rama y solicita abrir el navegador

#### Scenario: Fidelidad de recursos
- **WHEN** se comparan los recursos empaquetados con el prototipo versionado
- **THEN** sus bytes coinciden y se conservan las opciones de configuración y sus botones

#### Scenario: Recursos no publicados
- **WHEN** se solicita un archivo ajeno a la lista de recursos
- **THEN** el servidor devuelve 404
