---
name: ver-prueba-en-directo
description: Muestra al usuario una tarea web en directo desde Codex cuando pide reproducir una prueba, ver la pantalla, compartirla o ver qué está pasando. Coordina la CLI visor-pruebas y el enlace privado Tailscale.
---

# Ver una tarea web en directo

Usa esta skill cuando la persona quiera observar una tarea mientras Codex la ejecuta. Son ejemplos «Reproduce la prueba X y déjame verla», «Comparte la pantalla» y «Déjame ver qué está pasando».

## Resolver la tarea

1. Identifica la prueba o secuencia web en la petición y el contexto. Si no hay una tarea identificable, pregunta qué debe mostrar o hacer antes de abrir una sesión.
2. La captura muestra una pestaña dedicada. Si la tarea solo usa terminal, escritorio o una ventana nativa, explica que no es visible con este visor. No prometas compartir una pantalla existente.
3. Comprueba que `visor-pruebas` está disponible y ejecuta `visor-pruebas integrate doctor`. Requiere contrato 1 y Tailscale Serve privado. Si falla, comunica el requisito pendiente y remite al README del visor. No instales ni cambies la red automáticamente.
4. Para pruebas registradas, ejecuta `visor-pruebas integrate list --project RUTA` en la raíz del consumidor. Elige un identificador inequívoco. Si hay varias coincidencias, pide elegir. Si no existe, informa de ello.
5. Para una secuencia web que dirigirás tú, identifica la URL inicial y los pasos autorizados. Usa el modo guiado. No conviertas texto libre en comandos de shell.

## Abrir y seguir

- Genera un identificador único de solicitud y consérvalo en el hilo de trabajo. Consulta `integrate lookup --request ID` si una apertura anterior quedó incierta. Nunca repitas una ejecución incierta con otro identificador sin resolver su estado.
- Para una prueba usa `visor-pruebas integrate open --project RUTA --scenario ID --request SOLICITUD`. Para pasos guiados usa `visor-pruebas integrate open --project RUTA --url URL --request SOLICITUD`.
- Entrega de inmediato el campo `invitation` como enlace privado en esta conversación. Es una credencial de un solo uso. No lo guardes en archivos, registros ni evidencias. La espera de apertura es de 60 segundos.
- Espera la señal de imagen visible mediante `visor-pruebas integrate wait --session ID --after EVENTO --timeout 60`. Actualiza EVENTO con el valor devuelto hasta que `test` sea «en curso» o la sesión termine. La espera agotada no inicia otra sesión.
- En modo registrado, el supervisor ejecuta la prueba una vez. Espera eventos con `integrate wait` y comunica el resultado de esa sesión.
- En modo guiado, realiza los pasos solicitados sobre la pestaña dedicada con `integrate step --session ID --step-id ID_UNICO --json JSON`. Los pasos admitidos son `goto`, `click`, `fill`, `press`, `wait`, `assertText` y `read`. Consulta el contrato del README para sus campos. No envíes credenciales ni datos ajenos a la tarea. No solicites capturas.
- Cada paso tiene un identificador estable. Ante un fallo o respuesta incierta, comprueba el estado antes de repetir. Al terminar el modo guiado, usa `integrate finish --session ID --result superada`, `--result fallida` o `--result 'resultado desconocido'` según la evidencia. Cierra el vídeo al terminar.
- Si piden cerrar el directo, usa `integrate close --session ID`. Esto revoca el vídeo. Una prueba iniciada puede continuar. Consulta `integrate status --session ID` para comunicar su resultado por separado.

El directo caduca a los 15 minutos desde su creación. No declares una prueba superada por el mero cierre del vídeo. Los fotogramas permanecen en el transporte del visor y no se envían a modelos.
