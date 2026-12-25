# Arquitectura del editor

Primer hito: diagnóstico general, guía de arquitectura y extracción de estado de sesión y huellas sin cambio funcional. Revisión funcional registrada; implementación autorizada por la aceptación de la secuencia.

Diagnóstico en docs/ARQUITECTURA.md; primera extracción de sesión en video_studio/editor_session.py. Suite unit: 168 pruebas superadas con .venv; primer intento con Python de sistema falló por ausencia de NiceGUI, repetido correctamente con el entorno existente. Se revisó el diseño de vídeo y se actualizó su huella funcional.

## Cierre

Aceptación humana: «vale, funcionan todos los cambios. Guarda todas las specs, commit, push y versiona».

Candidata aceptada: `ae5d353f8b19ddc35ae04462af2911faea7d49edbc84d06b79e5d8448fa5e505`.

Archivo OpenSpec: `openspec/changes/archive/2026-12-25-arquitectura-editor`.
