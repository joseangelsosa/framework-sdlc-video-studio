# timeline-visual-editor

## Alcance e hito

Editor visual con pistas de imagen y audio, ajuste temporal con ratón, guion por corte, importación de bloques, prompt reutilizable para IA externa, narración por bloque, vista previa Reload y exportación final. El responsable autorizó el hito de las tareas 1.1 a 5.1 con «valido, adelane».

## Decisiones

- El responsable aprobó el alcance presentado con «apruebo con un cambio» y solicitó visualizar el contrato en forma de prompt para generar imágenes y guion compatibles.
- El diseño interpreta 1024 como ancho en píxeles, usa 720p como salida final predeterminada y 480 píxeles de ancho para la vista previa. Los elementos de una misma pista no se solapan y los huecos producen negro o silencio.

## Correcciones

2 de 2 ciclos consumidos. Los registros de `corrections/` documentan el aviso de narración desactualizada, la validación explícita y el tratamiento de WAV inválidos en la síntesis.

## Candidata y comprobaciones

- Candidata `df18239f5eb54a72cfb88f97d451eb9d27c7a9458cee4c764b33538c1c0f4943`.
- `checks/694f85d3-d043-4e3b-bb98-c80c44a2dd3f.json` registra 21 pruebas superadas sin omisiones, incluidas las pruebas reales de montaje.
- `checks/833b054d-f7d1-45b5-bcfc-562e34e740b0.json` registra la validación OpenSpec estricta correcta.
- En el navegador se comprobó el ajuste de un borde y su persistencia, la vista del prompt y el flujo de dos bloques con Kokoro, Reload y exportación. FFprobe confirmó H.264 a 1280 × 720 y AAC, con duración de 2.5 s.
- La revisión semántica cubrió las pistas, la importación, la persistencia, la narración y los perfiles de montaje. El aviso dinámico y el tratamiento de WAV inválidos se corrigieron y se repitieron las comprobaciones. La interfaz se comprobó antes de la última corrección, limitada a la validación del WAV.

## Cierre de la versión estable
Decisión del responsable: vale, tenemos versión estable. Guarda todas las specs abiertas, y hagamos commit y push.

Candidata aceptada: `2df2ba2ab94c9c97e4d4871c7c790173b6a25693e9eeef111cf4a845c53f4cec`

Archivo OpenSpec: `openspec/changes/archive/2026-12-23-timeline-visual-editor`. Comprobaciones actualizadas y control de aceptación correcto.
