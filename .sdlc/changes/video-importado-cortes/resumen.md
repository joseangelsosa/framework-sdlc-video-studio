# Vídeo importado y cortes · definición

Estado: definición funcional en curso. La persona solicita detenerse antes de implementar para cambiar el modelo. Sin planificación ni implementación autorizadas todavía.

## Decisiones

- «Editar vídeo» crea un proyecto vacío; también se pueden importar vídeos en proyectos existentes. Se arrastra un archivo por operación sobre la línea de tiempo.
- Hay una única pista visual compartida por imágenes y vídeos, sin superposición de capas visuales. La pista de audio de vídeo es compartida y distinta de voz y música; la música permanece abajo. La propuesta anterior de pistas visuales por vídeo y reordenación de capas queda sustituida.
- El vídeo se inserta al inicio si no hay visual anterior, o pegado al final del visual a su izquierda, incluso en un hueco. Al soltar sobre un visual, se inserta antes de este sin dividirlo. Se desplaza el contenido visual existente y sus clips enlazados; si hay conflictos, se desplazan también los clips que estorben y sus enlaces, conservando el orden.
- Vídeo y audio comienzan enlazados. Si no hay audio, se crea un clip de silencio enlazado. El audio se mezcla con las demás pistas activas; tiene ondas, volumen inicial del 100 %, controles de activación y volumen para la pista y para cada clip.
- Seleccionar uno o más clips y dividir en la marca incluye los clips enlazados que abarcan ese instante; los demás permanecen intactos y se informa. Cada fragmento conserva el enlace correspondiente y las fronteras se comportan como las existentes. Se puede dividir cualquier clip editable, incluida música y subtítulos, respetando enlaces.
- El guion se conserva en ambas partes; los subtítulos se dividen por tiempos y una frase atravesada se conserva en ambos fragmentos visibles. Al borrar se eliminan únicamente los clips seleccionados. Regenerar voz conserva cortes y posiciones, actualiza el audio sin alterar el montaje y avisa si la duración no encaja.
- La disolución se activa por defecto en cada frontera contigua visual, incluida imagen-vídeo, y se configura por frontera. Dura medio segundo, limitado para clips cortos, sin cambiar la duración. Si faltan fotogramas se mantiene brevemente el fotograma de borde. Los cortes de audio son exactos, sin transición automática.
- Ajustar vídeo a 16:9 preservando proporciones y añadiendo bandas. Admitir formatos que lea FFmpeg, validando y mostrando errores claros. Usar la primera pista de vídeo y la primera de audio disponibles.
- Guardar una única copia original del vídeo en el ZIP y reutilizarla para sus fragmentos. Admitir movimiento, recorte, selección múltiple, ajuste magnético, historial y guardado conforme a reglas existentes. Los límites automáticos incluyen los clips activos pertinentes y se mantienen las marcas manuales.

## Fuente y pendientes

Respuestas de la persona en las dos rondas interactivas de esta conversación. Las opciones sobre capas y vídeos ocultos quedaron sustituidas por la pista visual única. Pendiente contrastar detalles de los casos límite, formalizar preguntas y respuestas en refinement.json y elaborar el modelo y los artefactos OpenSpec antes de implementar.

## Planificación OpenSpec

Artefactos creados y validados estructuralmente. Revisión funcional en curso: pendientes transición al separar clips, voz regenerada demasiado corta y conflictos irresolubles de inserción (refinement.json, ronda 3). No se ha implementado código.

La persona decidió recordar la disolución por pareja y cancelar inserciones con conflictos irresolubles. Queda una aclaración sobre el silencio cuando la voz regenerada es demasiado corta.

## Revisión funcional

Las respuestas de la última ronda están incorporadas en refinement.json y en los escenarios. Revisión funcional sin dudas registrada con la huella vigente en functional-review.json. OpenSpec validado en modo estricto. Hito: listo para implementar; la persona ha pedido detenerse antes de código.

El diseño se contrastó con docs/ARQUITECTURA.md y se actualizó su revisión funcional; el comportamiento decidido permanece.

## Pausa durante implementación

Se detectó una decisión funcional pendiente sobre editar y regenerar el guion de un fragmento dividido. Se solicitó respuesta en el selector antes de continuar. La implementación parcial aún no está validada como candidata. Las pruebas nuevas de importación, división, ZIP y renderizado pasaron. La suite anterior detectó tres expectativas desactualizadas; se ajustaron las pruebas y el catálogo, queda repetir la suite completa al terminar.

## Candidata revisada

La decisión sobre guiones independientes está incorporada en OpenSpec y en la validación de regeneración. La importación comparte pista visual con imágenes y enlaza el audio de vídeo. Los cortes conservan intervalos de origen y enlaces, y las disoluciones se guardan por pareja. Se actualizaron el catálogo de operaciones, la ayuda y el alcance funcional.

La suite final ejecutó 181 pruebas, todas superadas y sin omisiones. OpenSpec estricto y las comprobaciones SDLC de unit y openspec pasan. La revisión de la candidata 6adf3f29e1e91ef70eeb37ee2639de480be9583a41efa450c81a853ebd382a66 devuelve ready. Se verificaron renders reales de FFmpeg y flujos automatizados; queda pendiente la aceptación humana de la candidata. No se realizó una sesión manual de arrastre en navegador ni se hizo commit.

## Cierre

Aceptación humana: «vale, funcionan todos los cambios. Guarda todas las specs, commit, push y versiona».

Candidata aceptada: `ae5d353f8b19ddc35ae04462af2911faea7d49edbc84d06b79e5d8448fa5e505`.

Archivo OpenSpec: `openspec/changes/archive/2026-12-25-video-importado-cortes`.
