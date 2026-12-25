# Design

## Diagnóstico
`ui.py` contiene una función de construcción con cierres para operación, proyecto, vista previa, historial, importación, generación y controles. `timeline_view.py` reúne presentación y scripts de interacción; `timeline_ripple.js` y `ripple.py` comparten reglas de desplazamiento. `project.py` mezcla datos, carga y recursos; `project_files.py` depende de resoluciones en `render.py`. Ya existen módulos de dominio y pruebas; no se justifica reescribirlos por completo.

## Arquitectura objetivo
- Dominio: proyecto, clips, intervalos y reglas de edición, sin dependencia de NiceGUI ni FFmpeg.
- Aplicación: casos de uso y estado de sesión; coordina dominio, historial y puertos de infraestructura, publica resultados para la presentación.
- Presentación: NiceGUI y adaptador de línea temporal; traduce eventos a acciones y refleja estado, sin ser dueña de reglas de montaje.
- Infraestructura: ZIP, almacenamiento, FFmpeg y narración, detrás de interfaces de aplicación apropiadas. Composición en el punto de entrada.
- Migración progresiva por casos de uso, con pruebas de comportamiento y compatibilidad; no se pretende MVC rígido ni una jerarquía de clases obligatoria.

## Primer hito
Extraer a un módulo de aplicación sin NiceGUI la construcción del estado inicial de sesión y las funciones de huella de contenido y de cambios pendientes. Mantener el contrato de diccionario usado por la interfaz durante la transición, sin cambiar sus rutas ni puntos de entrada. Las huellas deben seguir ignorando la marca de reproducción para la vista previa y considerar el estado de editor en la detección de cambios guardados. Las operaciones de guardar, historial y refresco siguen en UI por ahora.

## Transición hacia vídeo
El diseño de vídeo deberá tratar clips, intervalos fuente y enlaces como dominio; inserción y división como operaciones de aplicación atómicas; vista y arrastre como adaptadores; FFmpeg y ZIP como infraestructura. La sincronización entre reglas JS y Python necesita una fuente de verdad y pruebas de paridad antes de ampliarla. Decidir más extracciones cuando el análisis de implementación muestre un límite necesario.

## Riesgos
Cambios en detección de estado o compatibilidad de importación afectan guardado y vista previa; conservar funciones públicas existentes y probar cambios, selección, cursor y ausencia de proyecto. El tamaño reducido del primer hito no resuelve todo el acoplamiento existente.
