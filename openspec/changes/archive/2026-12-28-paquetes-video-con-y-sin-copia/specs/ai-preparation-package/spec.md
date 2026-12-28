## ADDED Requirements
### Requirement: Dos versiones de entrada
La aplicación SHALL ofrecer un ZIP contenedor con dos paquetes independientes, uno con el vídeo de análisis y otro sin vídeo. Ambos SHALL incluir el prompt y adjuntos disponibles. La versión sin vídeo SHALL indicar cómo reutilizar la grabación compartida anteriormente.
#### Scenario: Paquete completo
- **WHEN** la persona abre la versión completa
- **THEN** encuentra el vídeo de análisis, el prompt, la guía y los adjuntos
#### Scenario: Reutilizar vídeo
- **WHEN** la persona descarga la versión sin vídeo para otro perfil
- **THEN** recibe el nuevo prompt y adjuntos con la misma identidad y una guía para reutilizar el vídeo previo
