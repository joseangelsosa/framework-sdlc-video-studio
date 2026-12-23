# Diseño
La carga desde el equipo usa el track visual y conserva la posición de suelta en fotogramas. Una suelta anterior al primer clip coloca la imagen desde el inicio de vídeo hasta ese clip. En un hueco posterior se usa el punto de suelta. Si se suelta sobre un clip visual se coloca tras el último clip visual.

La duración llega al siguiente clip visual cuando existe. Sin clip a la derecha dura 60 fotogramas. En un track vacío se usa el inicio del vídeo para una suelta en ese punto y el punto de suelta para el resto. Si el nuevo clip supera el fin manual de salida, se amplía esa marca para incluirlo.

Las cortinillas se guardan como escenas de solo imagen y participan en las disoluciones habituales. Se conservan las reglas de movimiento y la validación del proyecto.
