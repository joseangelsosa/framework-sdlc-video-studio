# magnetic-block-ripple

## Alcance e hito

Empuje en cadena al mover o ampliar bloques, enlace entre fronteras y reconexión al vecino. Se conserva el enlace de imagen y voz.

## Decisiones

El responsable aprobó el alcance presentado con «apruebo». Los bloques unidos conservan el contacto. El símbolo de frontera permite separar y volver a unir vecinos. Los movimientos se limitan al fotograma cero. La pista de música permanece independiente.

## Correcciones

0 ciclos consumidos.

## Candidata y comprobaciones

Candidata 68e8442013eea8fd350c43854d9d2549165e433d834dd6031f8711be0f81aa92.

OpenSpec validó el cambio en modo estricto. La sintaxis de Python y JavaScript y la revisión de espacios de git diff no informaron errores. Se revisó estáticamente el cálculo de desplazamientos, los enlaces y la persistencia. Se adaptó la aserción existente de edición al empuje. No se ejecutaron pruebas automatizadas ni se comprobó la interacción en el navegador.

## Aclaración de alcance

El responsable indicó que los proyectos se crean desde ZIP y que la recuperación de proyectos anteriores queda fuera del alcance actual. Se eliminó la inferencia de enlaces antiguos.

## Aprobación de la candidata

El responsable indicó «revisado y aprobado. guarda la spec y añadimos más cambios.» para la candidata 68e8442013eea8fd350c43854d9d2549165e433d834dd6031f8711be0f81aa92.

Se incorporaron los requisitos aprobados a openspec/specs/guided-editor/spec.md. La puerta SDLC rechazó registrar la aceptación formal por falta de comprobaciones unit y openspec registradas, revisión de candidata y matriz QA. El cambio permanece activo hasta completar ese cierre. Al archivar, las especificaciones ya están sincronizadas.

## Evidencias automáticas de QA

Se añadieron ocho pruebas específicas de empuje, límites, enlaces, ampliación, persistencia y controles HTML. La suite completa ejecutó 39 pruebas, todas aprobadas, sin omisiones. OpenSpec validó el cambio en modo estricto.

Candidata comprobada 2d912659a60445c1ed60fef16789f46fc849980cc22031cb90ef0eb02647e682.

Los registros de ejecución están en checks/d50a0e3e-53eb-49ab-a305-92ce4513c21b.json y checks/93c313e5-b94b-4363-a787-4cd28e1cc6dc.json. La matriz qa-coverage.json relaciona los ocho escenarios con pruebas aprobadas. review.json recoge la revisión y sus límites. La puerta SDLC devuelve ready. Los gestos en el navegador quedan pendientes de verificación visual o automatización.

## Cierre

El responsable aprobó esta candidata con «sí». Se registró la aceptación de 2d912659a60445c1ed60fef16789f46fc849980cc22031cb90ef0eb02647e682 y la comprobación de aceptación fue satisfactoria.

OpenSpec archivó el cambio en openspec/changes/archive/2026-12-23-magnetic-block-ripple/. Los requisitos ya estaban sincronizados con la especificación principal. La validación estricta posterior pasó para los ocho elementos activos. No se realizó commit ni publicación.
