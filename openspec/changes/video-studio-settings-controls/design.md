## Contexto
Mejora solicitada durante la revisión visual de video-studio-ux-modernization. Se limita al prototipo.

## Patrones de diseño
Los controles reutilizables sincronizan el borrador con entradas accesibles. La vista previa lee ese borrador. El guardado valida todos los valores y cancelar los descarta. No se modifican motores ni formatos.

## Decisiones
Usar HTML, CSS y JavaScript locales. Los deslizadores mantienen entrada numérica precisa, resolución por tarjetas, colores por muestras e interruptores. La restauración afecta solo a la sección activa. La escucha utiliza señales sintéticas locales.

## Compatibilidad
Los valores se aplican a proyectos nuevos en el prototipo. Se conservan contratos existentes. La integración real espera aprobación visual.
