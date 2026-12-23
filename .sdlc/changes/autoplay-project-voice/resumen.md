# Reproducción de vista previa y regeneración de voz

## Decisiones
El responsable solicita el arranque automático de la vista previa y que el cambio de voz general regenere todos los bloques de audio antes de la versión 1.0. Confirma que las voces se generan exclusivamente con Kokoro y que los subtítulos editados deben conservar su texto al reajustar tiempos. Se conservan las voces específicas de bloque ya aprobadas y audios importados de proyectos anteriores; las narraciones de Kokoro y pendientes se generan nuevamente en todos los bloques narrables con su configuración efectiva. Se prepara la versión del paquete 1.0.0. La publicación y etiqueta de Git siguen pendientes de aceptación de ambas candidatas abiertas.

## Implementación
`ui.py` solicita `ui.video(..., autoplay=True)` solo para una nueva vista previa actualizada y conserva los controles. Si el navegador bloquea audio, solicita reproducción silenciada e informa. El guardado de las preferencias generales inicia directamente el lote de síntesis cuando cambia la configuración. `narration.py` identifica las voces de Kokoro y pendientes, y detecta voces antiguas incluso al volver al modo automático. La validación de salida indica la voz desactualizada. `subtitles.py` conserva frases manuales y reajusta sus bordes proporcionalmente en fotogramas cuando cambia la duración, o conserva la narración anterior si el ajuste no puede hacerse sin pérdida. Se mantienen los recortes y desplazamientos editados y los tiempos automáticos se reajustan según las reglas existentes. Se actualiza el catálogo de acciones, ayuda, documentación y `pyproject.toml` a 1.0.0.

## Verificaciones
- 163 pruebas ejecutadas y superadas; OpenSpec estricto correcto. Nueve escenarios y dos decisiones registrados en `qa-coverage.json` y `review.json`.
- Cliente simulado real de NiceGUI: imagen antes del vídeo, autoplay al terminar, refresco posterior sin autoplay, regeneración del lote y conservación de voces específicas, fallo parcial en Kokoro, audio demasiado corto para sus frases manuales, reintento, selección idéntica no regenera, audio ajeno a Kokoro se conserva. La prueba de cancelación confirma que no se recrea el reproductor si se cancela.
- Kokoro local real: síntesis de ef_dora (70 fotogramas) a em_alex (74 fotogramas), con ajuste de una frase editada y preservación exacta de su texto.
- Chrome headless con una política de reproducción restringida: se comprobó que la vista previa empieza silenciada y emite aviso cuando el navegador no permite audio automático. Perfil y vídeo temporales eliminados.
- Los cinco temas de ayuda afectados pasaron la comprobación respecto a la referencia previa. Catálogo regenerado y comprobado. No se necesitaron ciclos de corrección.

## Candidata
`c02d235ed5cd7f6858b63fa0fe4eafda2cc750a62697c481b9ba5525cad4e0fe`

Pendiente de aceptación humana previa al cierre SDLC y a publicar la versión 1.0.0 con etiqueta Git.

## Corrección tras las pruebas del responsable

Se detectó que las escenas podían permanecer en el proyecto después de borrar sus clips. La generación inicial, el cambio de voz y los reintentos consultan ahora el inventario de clips presentes. Solo se seleccionan escenas con clip de voz vivo. Se vuelve a comprobar antes de sintetizar y aplicar, y se descarta el archivo nuevo si el clip desaparece. El borrado parcial o completo impide la redistribución automática de tiempos. Deshacer restaura la elegibilidad según los clips recuperados.

Se ejecutaron 165 pruebas, todas superadas, y OpenSpec estricto. La simulación de interfaz prueba una voz borrada durante la síntesis y otra antes de comenzar. Se comprobaron los temas de ayuda narration y voices y se regeneró el catálogo. Se reservaron dos ciclos de corrección, el segundo para sincronizar el documento generado del catálogo.

## Cierre de la versión 1.0.0
El responsable acepta la candidata `c02d235ed5cd7f6858b63fa0fe4eafda2cc750a62697c481b9ba5525cad4e0fe` con la expresión «ahora sí estamos en la versión 1.0.0. Guarda, commit, push y prepara las etiquetas para marcar como 1.0.0». Se verificó la aceptación con el gate SDLC y se archivó OpenSpec en `openspec/changes/archive/2026-12-23-autoplay-project-voice/`.
