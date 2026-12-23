## Context

`Project.save` serializa los campos de montaje en `project.json`. Las imágenes y audio se copian en rutas relativas a la carpeta raíz. Hoy estas raíces son permanentes y la apertura solicita una carpeta. El ZIP de creación usa un contrato externo distinto al formato de montaje.

## Decisions

- El ZIP de proyecto contiene `project.json` con un identificador de formato, versión del contenedor, el modelo completo y la selección, escala y resolución de exportación. Cada recurso referenciado se incluye una sola vez. Las rutas permanecen relativas y se validan; una referencia no vacía pero ausente impide construir un ZIP incompleto.
- Guardar escribe un único ZIP mediante sustitución atómica del destino tras construirlo. Se propone `~/Documents/Video Studio/<título saneado>.zip`; la carpeta predeterminada se crea en el primer guardado. Se permite elegir ruta y se confirma una sobrescritura de otro archivo. El destino guardado nunca está dentro del espacio temporal.
- Abrir usa un archivo ZIP elegido desde el equipo; los anteriores se recuperan mediante una ruta local al JSON. El ZIP se valida antes de activar la nueva raíz; el JSON antiguo se carga y sus recursos se copian, sin alterar sus originales. La apertura conserva el estado sin sintetizar voz ni sustituir música automáticamente; la creación guiada mantiene la generación inicial.
- Se usa una carpeta temporal única por página, con subcarpetas por montaje. Un cambio se confirma si el montaje contiene cambios sin guardar; una importación inválida conserva el activo. La raíz anterior se elimina solo tras activar la nueva. Al cerrar la página se avisa mediante beforeunload y se limpia cuando vence la reconexión de la sesión; el cierre normal del proceso también limpia. Los proyectos anteriores y MP4 se conservan fuera de ese espacio.
- No se serializa el historial de deshacer de la sesión, la vista previa derivada ni los ejecutables locales. Las operaciones de archivo se documentan aparte de las acciones reversibles del historial.
