## Contexto
Python y NiceGUI 3 sirven la aplicación local. Quasar y Vue sostienen los controles; timeline_view.py genera pistas HTML/SVG y gestos JavaScript. live_preview.js controla el reloj y la mezcla. waveform.py obtiene picos reales con FFmpeg. La vista actual limita el visor y dedica espacio fijo a tarjetas e historial.

## Decisión tecnológica
Conservar NiceGUI/Quasar y componentes HTML, CSS y JavaScript locales. Usar splitters de Quasar o separadores accesibles propios y variables CSS para el diseño. Vue queda disponible para componentes complejos aislados. NiceGUI ya integra Tailwind, útil para utilidades existentes; los tokens CSS gobiernan el diseño. Evitar una segunda cadena de compilación.

Konva (MIT) facilita gráficos sobre canvas, pero las pistas actuales ya resuelven selección, enlaces y gestos con DOM/SVG accesible. Medir antes de incorporarlo. WaveSurfer (BSD-3-Clause en su repositorio) ofrece regiones y ondas, pero el reloj y las ondas existentes evitan duplicar reproducción y decodificación. Lucide ofrece iconos consistentes bajo ISC con avisos de terceros que deben conservarse; evaluar recursos SVG locales al integrar. No se requieren servicios externos.

PySide6/Qt Quick ofrece controles de escritorio y renderizado propio, con migración de interfaz y obligaciones LGPL/GPL o licencia comercial. Un frontend React o Vue independiente añade compilación, empaquetado y una frontera API. No hay evidencia de una limitación que justifique esas migraciones.

Fuentes consultadas: https://nicegui.io/documentation/splitter, https://nicegui.io/documentation/section_foundations, https://github.com/konvajs/vue-konva, https://github.com/katspaugh/wavesurfer.js, https://github.com/tailwindlabs/tailwindcss/blob/main/LICENSE, https://github.com/lucide-icons/lucide/discussions/4236, https://doc.qt.io/qtforpython-6/commercial/index.html.

## Distribución
Cabecera con proyecto, tema y acciones. En escritorio, recursos a la izquierda, visor central y propiedades a la derecha. Separadores ajustan el ancho y la altura de pistas. En ventanas estrechas los paneles se pliegan y el contenido puede desplazarse. La línea temporal conserva encabezados y escala, con historial accesible desde el espacio de trabajo.

## Patrones de diseño
Separar estado de presentación, controles reutilizables y adaptadores del editor. El prototipo usa un estado local con acciones reversibles y datos de ejemplo. En integración, los adaptadores llamarán a las operaciones existentes y el modelo seguirá siendo la autoridad de fotogramas y vínculos. Verificar con pruebas de geometría, gestos y compatibilidad.

## Riesgos y validación
Medir fluidez con proyectos grandes antes de cambiar el renderizador. Mantener el foco y controles de teclado, contrastes y etiquetas. Verificar proyectos antiguos, guardado, exportación y sincronización tras integrar. El prototipo utiliza ilustraciones y señales de audio sintéticas locales para las ondas. Simula el transporte y las reglas de edición básicas. La validación del motor real, enlaces magnéticos completos y compatibilidad pertenece a la integración. La aceptación humana del prototipo precede cualquier cambio al editor de producción.

La revisión del prototipo incluye un inventario de acciones y campos de la pantalla principal, las cinco pistas y los modales de proyecto y aplicación. Los controles del prototipo operan sobre datos de ejemplo en memoria y señalan las operaciones simuladas.
