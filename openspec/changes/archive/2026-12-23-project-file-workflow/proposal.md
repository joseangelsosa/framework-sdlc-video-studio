## Why

El editor tiene un panel de creación manual, ajustes y acciones de importación redundantes. Los recursos de trabajo se acumulan en disco. El montaje debe ser un archivo reutilizable y los recursos temporales deben liberarse al terminar la sesión.

## What Changes

- Abrir y Guardar pasan a ser acciones directas del proyecto. Guardar produce un único ZIP autocontenido con JSON versionado y recursos referenciados; el nombre inicial deriva del título en `~/Documents/Video Studio/`.
- Se conserva la creación guiada desde el ZIP de imágenes y guion. Se abre también el proyecto anterior mediante su JSON local para migrarlo sin alterar su carpeta.
- Los cambios se guardan automáticamente en una carpeta temporal durante la sesión. Al sustituir o cerrar el proyecto se libera esa carpeta. Se advierte si hay cambios pendientes; las exportaciones y los archivos guardados permanecen.
- La configuración local de herramientas queda accesible fuera del panel de proyecto.

## Capabilities

### Modified Capabilities
- `project-management`: persistencia portable y ciclo de vida de recursos.
- `guided-editor`: controles de archivo directos y restauración del estado de edición.
- `local-narration`: distinguir la generación inicial de la reapertura del estado guardado.
- `content-exchange`: retirar la creación manual de la interfaz.

## Impact

Modelo de proyecto, importación de paquetes, interfaz, catálogo de acciones, ayuda, documentación y pruebas.
