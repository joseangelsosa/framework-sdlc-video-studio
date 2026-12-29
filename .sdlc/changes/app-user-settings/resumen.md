# Configuración de aplicación por usuario

## Resultado
Cabecera con tema, idioma ES/EN y configuración. Primera apertura en oscuro y español. Las preferencias personales guardan herramientas, carpetas, valores para proyectos nuevos y preparación. Los prompts generales y perfiles se editan desde Configuración. Los contratos generados conservan sus datos.

Los archivos personales existentes prevalecen al actualizar; se inicializan solo los ausentes. Se conserva el catálogo antiguo de perfiles cuando no hay uno personal. Las claves nuevas tienen respaldo desde la distribución. El cambio de idioma mantiene el montaje y la preparación.

## Revisión
Se corrigieron la traducción accidental de contenido del usuario, la pérdida de cambios entre pestañas, la selección de perfiles y la creación del proyecto vacío. Se revisó la interfaz local en ES y EN con un montaje abierto y se inspeccionaron los diálogos de configuración, prompts y perfiles.

## Comprobaciones
262 pruebas unitarias superadas. OpenSpec estricto superado. Comprobación de ayuda: appearance, local-tools, app-settings y prompt-hub. Sintaxis JavaScript y diff sin errores. Dos ciclos de corrección usados.

## Candidata
8ea98609c19dd0bd55f669426a1e340d63b34e510df1ea960c79cc77b0c0ed5e

SemVer menor compatible: se añaden preferencias e idiomas sin cambiar el formato de proyectos existentes. Pendiente de aceptación humana y archivo OpenSpec. Sin commit ni publicación.

## Aceptación y cierre 1.4.0

La persona aceptó la candidata consolidada con «te ha quedado genial, y es muy útil. Guarda specs, commit, push y subida de versión para abordar el siguiente cambio,». Huella 0f5f2a18b32d1573d305f3c9df7f18541b139e60934ff12112db3b7675453946. Suite completa y OpenSpec vigentes para esta candidata.

Archivo OpenSpec `openspec/changes/archive/2026-12-29-app-user-settings/`.
