## Alcance
Prototipo aislado de Video Studio. La integración con el editor y la exportación real quedan pendientes de aceptación.

## Cambios
Cada pista de audio tiene un ojo independiente y un único botón de volumen. Apagar el ojo silencia su ganancia sin reiniciar otras fuentes. Historial lateral más ancho y regla ampliada. Cabecera con acciones visibles y configuración más legible. Shift permite seleccionar varios clips y moverlos juntos.

## Revisión
Se corrigieron dos hallazgos en dos ciclos. Las ganancias individuales evitan cortes al cambiar visibilidad. Los recursos añadidos a pistas ocultas ya no quedan seleccionados invisiblemente. La exportación simulada refleja las pistas silenciadas.

## Evidencias
Cuatro suites de Chrome superadas. Pruebas unitarias y OpenSpec estricto superados. Ayuda comprobada para timeline, voices, music, multi-selection y app-settings. Revisión exploratoria de las tres pistas y del ancho móvil.

## Estado
El gate conserva el bloqueo por falta de informes estructurados del navegador. Quedan la validación humana y la integración posterior. Sin commit ni merge.
