## Alcance
Mejora independiente solicitada tras revisar el prototipo de video-studio-ux-modernization. Se limita al modal Proyectos nuevos y la ayuda de configuración. No modifica motores ni formatos.

## Resultado
Deslizadores sincronizados con campos precisos, tarjetas de resolución, muestras de color, interruptores, vista previa, restauración por sección y escucha sintética local. Cancelar descarta el borrador. El prototipo guarda preferencias en memoria. Su aplicación a proyectos reales corresponde a la integración.

## Revisión
QA detectó validación incompleta al cambiar de sección y desincronización de resolución y voz. Se corrigieron en dos ciclos. Playwright verifica límites, campos ocultos, restauración, guardado, cancelación y volumen de la muestra. Captura visual en evidence/prototype-settings-visual.png.

## Verificaciones
Candidata 2f7211498cea699f45dd2dd4b0ae50c3ec4b9fc6bd94f503c45095ba2fe49aa7. Chrome, 285 pruebas unitarias y OpenSpec estricto superados. Ayuda app-settings comprobada con tools/check_help_updates.py.

## Validación humana
Pendiente de revisión visual. La integración y la matriz formal QA permanecen pendientes. No se ha realizado commit ni merge.

Evidencia actualizada antes del commit

checks/10c25436-c13a-4ca9-8b6a-8b4db8a376d9.json
checks/fd99d69a-ae73-4dac-85fc-c1f80b00a7e2.json

La persona solicita un commit local para probar en casa. La integración y el merge siguen pendientes de su confirmación.
