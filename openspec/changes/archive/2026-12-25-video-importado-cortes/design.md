# Design

## Context
El editor tiene clips de imagen, voz, subtítulos y música, enlaces y desplazamiento magnético. Los proyectos se guardan en ZIP y la vista previa y exportación deben compartir el montaje.

## Goals / Non-Goals
- Un modelo temporal con fuente original, intervalo fuente y posición de montaje por fragmento; la edición no destruye medios.
- Compatibilidad de apertura de proyectos anteriores y persistencia de los nuevos datos.
- Sin pistas visuales apilables ni superposición de clips visuales. Sin edición de velocidad ni publicación.

## Decisions
- Una pista visual acepta imágenes y vídeos; una pista de audio de vídeo compartida es independiente de voz y música. Los audios de vídeo pueden activarse y ajustar volumen por pista y clip, y se mezclan con voz y música. Los niveles de pista y clip se multiplican; desactivar cualquiera silencia el clip.
- Importar un archivo por arrastre. Copiar el original una vez al proyecto, validar vídeo y pistas mediante FFmpeg, usar primera pista de vídeo y de audio; si falta audio, representar silencio enlazado.
- Insertar en cero o inmediatamente después del visual anterior; al soltar sobre otro se inserta antes. Desplazar los visuales posteriores y sus enlaces; propagar colisiones en otras pistas conservando orden y sincronización. Si el vídeo cabe en un hueco, conservar el resto del hueco sin desplazar clips posteriores. La operación completa es deshacible; si las restricciones son incompatibles se cancela íntegramente y se informa.
- El corte actúa en la marca sobre clips seleccionados y enlazados que la atraviesan; informar los no divididos. Registrar posición, límites de fuente y enlaces de ambos fragmentos. Borrar solo la selección deja huecos.
- Guion duplicado y subtítulos divididos temporalmente, incluida una frase atravesada en ambos fragmentos. Cada copia de una frase dividida se edita independientemente. Aunque voz y subtítulos estén desplazados, dividir uno divide el otro en el instante equivalente de fuente. Si la voz regenerada es demasiado corta, conservar la anterior y avisar; rellenar con silencio cualquier tramo que esta tampoco cubra.
- Cada frontera visual contigua dispone de disolución predeterminada de hasta 0,5 s sin alterar duración; mantener fotograma extremo si falta material. La preferencia se recuerda para la misma pareja de fragmentos incluso si se separa y vuelve a juntarse. No aplicar fundido sonoro automático. Sin visuales, los audios activos generan salida con imagen negra. Usar iguales reglas en preview y exportación.
- Guardar vídeo original una sola vez y referencias, tiempos, enlaces, controles y transiciones en el ZIP; abrir proyectos anteriores conservando comportamiento existente. Las marcas manuales se mantienen y las automáticas consideran clips activos pertinentes.

## Risks / Open Questions
- La propagación de colisiones entre enlaces puede formar cadenas o restricciones incompatibles; debe ser atómica y comunicar cualquier fallo. Los conflictos irresolubles cancelan toda la operación.
- Vídeos largos pueden aumentar el tamaño del proyecto y tiempo de procesamiento; reutilizar el recurso, sin imponer límites no decididos.
- El comportamiento detallado de la transición y de textos al partir frases debe verificarse con escenarios sobre fotogramas y tiempos.

## Encaje en la arquitectura

Seguir `docs/ARQUITECTURA.md`: modelo e intervalos en dominio; inserción y división atómicas en aplicación; presentación del arrastre y selección en el adaptador de interfaz; ZIP y FFmpeg en infraestructura. Contrastar las reglas de desplazamiento de Python y JavaScript con pruebas para evitar resultados divergentes. Extraer las responsabilidades necesarias por casos de uso y preservar el formato mediante migración y pruebas, sin reescribir todo el editor.

Los fragmentos tienen guiones y narraciones independientes. Regenerar uno conserva su intervalo y posición, sin modificar los demás. Si la nueva voz no cubre su intervalo, se conserva la anterior y se avisa.
