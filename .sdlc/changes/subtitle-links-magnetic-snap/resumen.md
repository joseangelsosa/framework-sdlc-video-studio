# Enlaces de subtítulos y ajuste magnético

## Decisiones
El responsable solicita dos ajustes antes de la versión 1.0: enlace entre narración y subtítulos, y sugerencia de fronteras durante movimiento y recorte. Confirma que desvincular solo separa el movimiento, manteniendo los recortes de voz y subtítulos sincronizados, y que una guía vertical debe ajustar al fotograma exacto al soltar. Se aplica una tolerancia de ocho píxeles limitada entre uno y seis fotogramas. Recuperar el enlace conserva la distancia entre elementos, siguiendo el comportamiento de imagen y voz.

## Implementación
El clip de voz guarda enlace, desplazamiento y eliminación de subtítulos (`timeline.py`). Los grupos derivados tienen idénticos recortes y selección estable; se incluyen en el solver de empuje y sus posiciones se usan al renderizar (`ripple.py`, `subtitles.py`). Se reservan los intervalos de voz pendiente para evitar solapamientos al generar posteriormente. El ZIP guarda los nuevos campos y la selección. Los proyectos anteriores reciben enlace activo y desplazamiento cero.

`timeline_ripple.js` calcula los ajustes cercanos a fronteras visibles y verifica que el destino permanezca estable. `timeline_view.py` dibuja el grupo, el símbolo de enlace y la guía vertical, actualiza ambos durante el arrastre y confirma el delta mediante el mismo solver Python. El catálogo incluye enlazar y separar subtítulos; seis temas de ayuda y la documentación funcional se actualizaron.

## Comprobaciones y revisión
- 146 pruebas ejecutadas y superadas; 19 elementos OpenSpec validados en modo estricto. La cobertura de los 12 escenarios y dos decisiones queda registrada en `qa-coverage.json` y `review.json`.
- `test_subtitle_links.py`: movimiento transitivo e independiente, ambos recortes, reanudación, historial, borrado, ZIP, defaults anteriores, colisiones y enlaces horizontales.
- `test_magnetic_snap.py`: el solver JavaScript y Python coinciden en ajustes de movimiento múltiple, extensión a izquierda/derecha y recorte de subtítulos, cercanía, destino estable y rechazo de candidatos inválidos. Verifica sintaxis y conexión de guía/cancelación.
- Prueba local Chrome headless con HTML de la línea de tiempo y eventos de puntero: guía vertical al acercar el límite, delta exacto tras soltar, ocultación de guía y evento de enlace de subtítulos; resultado PASS. El perfil temporal de prueba se eliminó.
- `test_subtitles.py`: render real de vista previa y vídeo final con FFmpeg/CoreText, verificando fotogramas antes/después de desplazar los subtítulos y la desactivación de pista.
- Los seis temas modificados superaron el comprobador de ayuda respecto a la referencia previa; catálogo regenerado y verificado. No fue necesario reservar ciclos de corrección.

## Candidata
`a46b67a6b65c8305009ccc0ebef7f8d92f3021141f1b629071501404d59d1988`

Pendiente de aceptación del responsable antes de archivar y publicar la versión 1.0.

## Ajuste posterior de activación
El responsable solicitó subtítulos activados por defecto y el mismo botón de activación para música. Ambos estados son verdaderos cuando el proyecto carece de preferencia y respetan un valor explícito guardado. La música desactivada se omite de la mezcla y validación de la salida sin modificar sus clips, recursos, volumen o intervalo. Se actualizaron la ficha y los requisitos de activación, el catálogo y los temas de subtítulos, música e historial. La prueba real de render verificó música audible o silenciada y duración idéntica en vista previa y exportación. Se corrigieron dos detalles de las nuevas pruebas en un ciclo: argumento nominal de resolución y lista mutable de errores reutilizada por el mock. Suite final 150 pruebas superadas y 18 escenarios cubiertos, OpenSpec estricto correcto. Pendiente de aceptación.

## Cierre
Decisión del responsable: «vale, funciona genial.»

Candidata aceptada: `a46b67a6b65c8305009ccc0ebef7f8d92f3021141f1b629071501404d59d1988`. Gate de aceptación correcto.

Archivo OpenSpec: `openspec/changes/archive/2026-12-23-subtitle-links-magnetic-snap`; cuatro capacidades sincronizadas, 18 especificaciones vigentes validadas. La publicación y etiqueta de la versión 1.0 quedan para cuando se complete el cambio adicional de cancelación solicitado por el responsable.
