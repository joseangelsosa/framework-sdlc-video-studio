# zip-project-onboarding

## Alcance e hito

Importación directa de ZIP al crear un proyecto, validación segura, prompt que solicita el paquete y guía inicial. El responsable autorizó el cambio al pedir «hagamos el cambio nosotros» y que la primera pantalla acepte un paquete como el adjunto.

## Decisiones

- Se conserva el contrato versión 1. El ZIP admite un JSON y las imágenes en su misma carpeta.
- La carpeta se crea bajo `workspace/` con un identificador único.
- El usuario selecciona el idioma y la voz antes de generar la narración.
- `timeline-visual-editor` permanece abierto para aceptación. Esta ampliación incorpora una capacidad nueva.

## Correcciones

0 de 2 ciclos consumidos. El error del lanzador temporal de prueba se resolvió usando el puerto configurable de la aplicación.

## Candidata y comprobaciones

- Candidata `9a84d7597471e9c6fe721df663e6fc11715ba5f070e2e724114e39512b85f7d4`.
- `checks/2aea003e-3025-42c1-810d-1913e15134d2.json` registra 25 pruebas superadas sin omisiones.
- `checks/b75587d5-f1e4-4ed4-a370-8c7ea34c64ac.json` registra OpenSpec válido en modo estricto.
- Se cargó el ZIP adjunto en una instancia local temporal. La interfaz creó el proyecto y mostró sus cuatro bloques con imágenes, guiones y tiempos iniciales. La instancia de prueba se detuvo.
- La revisión semántica cubrió la validación de rutas, límites, referencias, creación sin sobrescritura y flujo de entrada.
