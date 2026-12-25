# Reparación de importación externa

Se sustituyó la cola interna de Quasar por un envío multipart a la sesión. Se quitó el límite de imagen del transporte de vídeos y se conserva la validación de imágenes en el servidor. Chrome aislado importó imagen y vídeo mediante arrastre. Se añadió una prueba del envío y del error HTTP.

## Cierre

Aceptación humana: «vale, funcionan todos los cambios. Guarda todas las specs, commit, push y versiona».

Candidata aceptada: `ae5d353f8b19ddc35ae04462af2911faea7d49edbc84d06b79e5d8448fa5e505`.

Archivo OpenSpec: `openspec/changes/archive/2026-12-25-reparar-importacion-externa`.
