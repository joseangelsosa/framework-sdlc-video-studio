## Why

La persona quiere realizar dentro de Video Studio el intercambio que hoy hace con su IA externa. La aplicación ya genera el prompt, y el ZIP que prepara la IA ya es el formato de entrada del montaje.

## What Changes

Añadir una opción para enviar el prompt actual desde el asistente de creación, conversar con la IA mientras pide aclaraciones y recoger el ZIP que esta genere. El usuario aporta el contexto y los materiales desde la aplicación. Video Studio descarga el ZIP y lo carga con el mismo importador que usa el recorrido manual. La primera entrega se limita a Crear vídeo desde imágenes y guion. El flujo de grabaciones se decidirá después.

## Capabilities

### New Capabilities

- `openai-direct-generation`: conversación con el modelo y entrega de un ZIP compatible a la ruta de importación.

### Modified Capabilities

Ninguno. Los contratos de imágenes y sesión, el proyecto, el montaje y la importación manual conservan su comportamiento.

## Impact

Afecta al asistente de creación, a la configuración de conexión y contexto y a la ayuda. SemVer propuesto: minor. La orquestación audiovisual, la síntesis remota de voz y el rediseño de contratos quedan fuera del alcance.
