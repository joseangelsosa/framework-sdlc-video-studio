# Propuesta

## Motivo

Video Studio necesita reunir escenas, materiales externos y narraciones locales en un flujo reproducible de montaje de vídeo.

## Cambios

- Crear, guardar y reabrir proyectos con escenas ordenadas, guion, imagen y narración.
- Consultar y exportar prompts y contratos para producir materiales externos.
- Validar las entradas y exportar un MP4 local con duración por narración.
- Generar opcionalmente narración por escena con la instalación local existente de Kokoro y permitir importar audio.

## Capacidades

### Nuevas

- project-management: gestión y validación de proyectos y escenas.
- content-exchange: prompts y contratos de materiales externos.
- video-rendering: montaje y exportación local.
- local-narration: generación local opcional de narraciones.

## Impacto

Nueva aplicación Python con interfaz NiceGUI y montaje FFmpeg. Kokoro se invoca mediante un proceso con su intérprete configurado. No se instalarán dependencias ni se modificarán otros proyectos como parte de este cambio.
