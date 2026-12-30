## Contexto
La persona revisa el prototipo antes de integrar cambios en el editor.

## Patrones de diseño
Separar estado por fotogramas, renderizado y controles. Usar transacciones con historial para cambios reversibles y controles nativos accesibles. Verificar límites y reproducción mediante pruebas de navegador.

## Decisiones
Historial cronológico en una región de altura fija. El final automático sigue los clips de contenido; la música de fondo sigue ese final cuando se creó como cama. La inserción desplazará hacia la derecha los bloques afectados con sus vínculos, conservando posiciones en fotogramas. Web Audio local reproduce muestras sintéticas sincronizadas. Los intervalos se editan con dos extremos sobre la forma de onda y lectura temporal.

## Compatibilidad
Los cambios se limitan al prototipo. Cancelar modales conserva el estado. Los controles de color permiten fondo independiente con contraste inicial automático. Integración real y validación de formatos quedan pendientes de aceptación.
