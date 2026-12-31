## Patrones de diseño
Reutilizar callbacks del editor y detalles de escena. Mantener el estado en la sesión NiceGUI y las reglas de montaje en sus módulos. CSS adaptable sin nueva arquitectura.

## Decisiones
Recursos muestra los elementos del proyecto activo. Seleccionar un recurso sincroniza la selección del montaje. El inspector reutiliza los detalles existentes y las acciones específicas de pista. El visor conserva el reproductor actual. Los paneles laterales admiten ajuste de ancho en escritorio.

## Entradas independientes
La interfaz modernizada se ejecuta desde video_studio.ui_modern. video_studio.ui conserva la interfaz anterior. Los módulos de negocio y recursos se comparten.
