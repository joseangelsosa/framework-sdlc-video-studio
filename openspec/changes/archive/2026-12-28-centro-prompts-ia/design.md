# Diseño
El centro ofrece perfiles con instrucciones editables y un tipo de salida fijo para cada flujo. Los perfiles incluidos se restauran desde valores de fábrica. Los perfiles se guardan localmente y se importan o exportan como JSON. Las reglas de intercambio se añaden desde la aplicación.

El contrato de sesión admite una selección visual por fragmento. Los clips referencian el original, las capturas se extraen localmente y las imágenes generadas se incluyen en el ZIP. Se conservan las versiones anteriores. El flujo de imágenes sigue usando su contrato existente.

## Patrones de diseño
Separar catálogo y persistencia de perfiles, composición de prompts e importación multimedia. La interfaz coordina las acciones y reutiliza los modales existentes. Las pruebas verifican restauración, transferencia y montaje mixto.
