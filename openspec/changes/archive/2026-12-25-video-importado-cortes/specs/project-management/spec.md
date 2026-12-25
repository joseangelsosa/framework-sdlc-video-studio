## ADDED Requirements

### Requirement: Persistencia de vídeos editados
La aplicación SHALL guardar en el ZIP una sola copia de cada vídeo importado y el estado necesario para reconstruir sus fragmentos, intervalos fuente, posiciones, enlaces, controles de audio y disoluciones. SHALL abrir proyectos anteriores conservando su contenido y comportamiento existente.

#### Scenario: Guardar y reabrir
- **WHEN** se guarda y reabre un proyecto con vídeo dividido y una disolución desactivada
- **THEN** se recuperan los fragmentos y ajustes y se reutiliza el recurso original guardado

#### Scenario: Proyecto anterior
- **WHEN** se abre un proyecto creado antes de esta funcionalidad
- **THEN** se conservan sus imágenes, audios, tiempos y ajustes existentes
