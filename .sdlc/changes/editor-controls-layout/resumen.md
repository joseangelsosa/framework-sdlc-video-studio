# Distribución de controles del editor

## Alcance e hito

Ficha aprobada para reorganizar la cabecera en tres bloques, situar los controles de audio junto a las pistas, simplificar el zoom y mantener las acciones de montaje. Descripciones en un máximo de 500 ms. Editar vídeo queda visible y deshabilitado hasta su desarrollo.

Hito propuesto: implementar las tareas 1.1 a 3.1 de openspec/changes/editor-controls-layout/tasks.md y verificar pruebas y comportamiento en navegador.

## Decisiones

El responsable del proyecto respondió «sí» a la ficha completa presentada en la conversación. Registro y huella en refinement.json. El responsable respondió «sí» a continuar con la implementación y las pruebas del plan presentado.


## Correcciones

1 ciclo consumido. La revisión inicial detectó botones de pista sin proyecto. Se ocultaron hasta cargar uno. Registro en corrections/01.json.

## Candidata y comprobaciones

Candidata `858e8abcd3eb6b5793b053f9eed1e5f6e6757f1699e64be8d9e1b8d89e9dfd62`.

- 74 pruebas superadas sin omisiones y validación estricta de OpenSpec correcta. Evidencias en checks/.
- Navegador local comprobado con proyecto vacío, ZIP válido e inválido, volumen de voz guardado, música independiente, selector y descripción visible.
- Matriz de los 18 escenarios en qa-coverage.json. Revisión en review.json. El retardo de 250 ms se verificó en la configuración y la descripción se observó en el navegador.

## Aceptación

El responsable indicó «sí, apruebo guardado commit y push». El control de aceptación fue válido para la candidata presentada.

## Cierre

OpenSpec sincronizó editor-workspace y guided-editor y archivó el cambio en openspec/changes/archive/2026-12-23-editor-controls-layout/. La validación estricta del conjunto pasó con 10 elementos.
