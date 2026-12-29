# Controles visuales y preferencias de proyecto

La configuración organiza las categorías y añade navegación secundaria para los valores de proyectos nuevos. La voz automática permite seleccionar voz y velocidad para español y las variantes de inglés. Los bloques conservan sus ajustes explícitos y los contratos de sesión conservan el idioma solicitado.

Los fundidos admiten colores RGB en preferencias y proyectos. Los proyectos anteriores con black y white siguen funcionando. Los proyectos que contienen RGB requieren esta versión o una posterior. Las tarjetas principales de creación son mayores y usan un fondo distinto de las acciones del proyecto abierto. Las acciones secundarias se desactivan sin proyecto.

## Revisión

Candidata e8909488eaae0923dae1145404f2b2d8112e7af5908ad0ffd33b8fdc15d9f479. La suite ejecutó 268 pruebas y superó las 268 sin omisiones. OpenSpec superado. La matriz QA cubre los 14 escenarios. Las comprobaciones de ayuda de app-settings, projects, voices y fades confirmaron las actualizaciones.

La revisión detectó problemas de compatibilidad de voz, borradores y regeneración. Se corrigieron y se repitió la suite completa. Se verificaron los colores con FFmpeg y la presentación de escritorio en navegador. La detección de idioma es heurística. No se verificó visualmente cada tamaño de pantalla.

## Aceptación y cierre 1.4.0

La persona aceptó la candidata consolidada con «te ha quedado genial, y es muy útil. Guarda specs, commit, push y subida de versión para abordar el siguiente cambio,». Huella 0f5f2a18b32d1573d305f3c9df7f18541b139e60934ff12112db3b7675453946. Suite completa y OpenSpec vigentes para esta candidata.

Archivo OpenSpec `openspec/changes/archive/2026-12-29-project-controls-and-colors/`.
