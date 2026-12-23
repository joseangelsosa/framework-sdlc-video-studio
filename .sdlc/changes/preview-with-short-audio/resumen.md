# Vista previa con audio corto
La captura coincide con un proyecto local cuyo render directo terminó correctamente. El usuario observa un bloqueo en la interfaz. Se reforzará el tratamiento de audio fuera de origen y la duración de salida, además del aviso cuando la interfaz esté ocupada.

## Candidata
`2df2ba2ab94c9c97e4d4871c7c790173b6a25693e9eeef111cf4a845c53f4cec`

Se garantizan silencio y duración explícita de salida. Los recortes fuera del audio disponible producen silencio. La interfaz avisa si hay una operación en curso.

## Verificaciones
88 pruebas superadas y OpenSpec estricto correcto. Una prueba de navegador reprodujo la cortinilla tras finalizar la voz. El proyecto guardado de la captura también se pudo renderizar directamente antes de la corrección, por lo que la causa exacta de la interrupción de la interfaz sigue sin confirmarse.

## Aceptación
Pendiente de aceptación humana.

## Cierre de la versión estable
Decisión del responsable: vale, tenemos versión estable. Guarda todas las specs abiertas, y hagamos commit y push.

Candidata aceptada: `6524f9a9749eb2b3c37296368e6bd55ad1d5babed4547366e71ccd66af28b1f4`

Archivo OpenSpec: `openspec/changes/archive/2026-12-23-preview-with-short-audio`. Comprobaciones actualizadas y control de aceptación correcto.
