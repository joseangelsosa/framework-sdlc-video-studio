# Video Studio

## Contexto

Aplicación independiente para construir vídeos a partir de imágenes, guiones y narraciones generados externamente. El montaje será determinista. Consulta docs/ALCANCE-FUNCIONAL-MVP.md para distinguir decisiones de propuestas.

## Desarrollo

- Usa las skills SDLC y OpenSpec para definir, planificar, implementar, revisar y cerrar cambios.
- Una persona asume las responsabilidades por defecto. Las expresiones inequívocas de aceptación permiten continuar al siguiente paso presentado dentro del alcance.
- Registra decisiones, comprobaciones y ciclos en .sdlc/changes/<id>/.
- Mantén los contratos, prompts y dependencias de Video Studio dentro de este proyecto.
- Python, NiceGUI y FFmpeg son candidatos pendientes de aprobación. Kokoro TTS queda para una fase posterior.
- Respeta los permisos del entorno. Commit, publicación, instalación de dependencias y despliegue requieren instrucciones específicas.
