# Entrada de interfaz versionada

Se corrigió el comando habitual para abrir directamente los recursos visuales de original-ux, sin los recorridos intermedios. El menú Nuevo contiene Abrir proyecto. Se mantienen los editores anteriores mediante VIDEO_STUDIO_WEB_EDITOR=1 y VIDEO_STUDIO_LEGACY=1.

La interfaz versionada es el prototipo con datos de ejemplo y exportación simulada. Para editar proyectos reales se conserva el editor conectado.

Comprobaciones: 308 pruebas unitarias, OpenSpec estricto, comprobaciones de ayuda, identidad byte a byte de nueve recursos frente a original-ux y HEAD. Chrome verificó ambos menús y la apertura del panel. Se cerraron los dos servidores de demos anteriores. Sin commits ni publicaciones.
