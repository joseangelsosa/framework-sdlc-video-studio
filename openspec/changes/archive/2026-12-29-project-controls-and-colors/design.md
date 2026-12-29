# Diseño
La configuración conserva su menú principal y añade navegación secundaria dentro de Proyectos nuevos para vídeo, audio, subtítulos y narración. Todas las categorías muestran su propósito y estado activo. Cada categoría conserva el borrador al navegar. Las etiquetas y descripciones se traducen.

La narración admite idioma automático y voces y velocidades por idioma. La detección distingue español e inglés y usa la variante inglesa elegida, estadounidense por defecto. Los ajustes explícitos del bloque y el idioma solicitado por un contrato de sesión conservan prioridad. Los valores antiguos de idioma fijo siguen siendo válidos. Los fundidos usan valores RGB de seis dígitos y aceptan black y white de proyectos anteriores. Se validan antes de guardar y se convierten al formato de FFmpeg para la exportación.

Las acciones de creación se muestran en tarjetas cuadradas grandes. Abrir permanece en Nuevo proyecto. Las del proyecto abierto usan tarjetas cuadradas más pequeñas con otro fondo e incluyen Guardar, voz, pronunciación, fundidos, subtítulos, música y volúmenes de voz, música y vídeo. Sin proyecto las acciones secundarias permanecen desactivadas. Exportar permanece junto al visor. Los controles contextuales de pistas conservan sus acciones.

## Patrones de diseño
Compartir la edición de voces y colores entre preferencias y proyecto. Centralizar la validación de colores y la resolución de voz. Usar el catálogo existente para los nombres de las acciones.
