# Cobertura de controles del prototipo

Referencia del inventario: `video_studio/ui.py`, `timeline_view.py`, `settings_ui.py`, `voice_settings_ui.py` y `help_topics.json`. La interfaz de ejemplo usa datos locales. Los nombres pueden variar para adaptar la distribución.

## Pantalla principal

| Control actual | Entrada en el prototipo |
| --- | --- |
| Vídeo con IA, imágenes y guion, edición manual, abrir | Menú Nuevo |
| Título, guardar, música, volúmenes, voz, pronunciación, fundidos, subtítulos | Menú Proyecto |
| Tema, idioma, configuración, ayuda e información | Botones visibles de cabecera |
| Inicio, reproducir/pausar, fin, volumen y silencio | Transporte de Vista previa |
| Exportar, validar entradas, cancelar progreso | Botón junto al transporte y diálogo de exportación |
| Captura, añadir bloque, reintentar narraciones, disolución | Barra de Línea temporal |
| Dividir, vincular, deshacer, rehacer, marcas y ajuste automático, zoom | Barra de Línea temporal y atajos indicados |
| Selección, desplazamiento, recorte, ajuste, enlaces y disolución de frontera | Clips, bordes y botones de enlace en la línea temporal |
| Propiedades, detalles, historial y restauración | Inspector, menú contextual e historial lateral |
| Recursos, búsqueda y filtros | Panel Recursos |

## Pistas

| Pista | Acciones |
| --- | --- |
| Visual | Añadir imagen en el cursor; acceso adicional para vídeo. Selección y detalles del bloque. |
| Audio vídeo | Ojo de visibilidad y silencio, volumen general y audio del clip mediante doble clic o menú contextual. |
| Narración | Ojo de visibilidad y silencio, volumen y enlace con el visual y los subtítulos. |
| Subtítulos | Activar/desactivar, editar frases y estilo, muestra y enlaces con voz. |
| Música | Ojo de visibilidad y silencio, volumen y añadir música. Doble clic abre el diálogo de música. |

Los botones de vínculo distinguen visual y voz, vídeo y audio, y voz y subtítulos. Las fronteras contiguas ofrecen disolución. Los tres volúmenes de proyecto comparten valores entre sus accesos.

## Modales

| Diálogo | Controles y recorridos |
| --- | --- |
| Configuración de aplicación | General con tema e idioma; herramientas FFmpeg, FFprobe, Python y carpetas; proyectos nuevos; preparación; prompts y ayuda. |
| Proyectos nuevos | Vídeo con resolución, escala y colores; audio con niveles y activación; subtítulos con tamaño, color y fondo; narración automática por idioma o voz fija con velocidad. Estos valores se guardan por separado del montaje abierto. |
| Preparación y prompts | Perfiles de imágenes y sesión, prioridad visual, editor de instrucciones con guardado independiente, restauración, gestión de perfiles, importar, exportar, copiar y editar. |
| Crear desde imágenes y guion | Perfil, editar, crear, restaurar, importar, instrucciones, prompt, copiar JSON y prompt, selección de ZIP. |
| Vídeo con IA | Original y omisión de compresión, perfil, preparación, transcripción, referencias, logo, prioridad, prompt, descargas y respuesta ZIP. |
| Voz y pronunciación | Idioma automático o fijo, voces y velocidades; términos, lecturas, añadir, eliminar y escucha de ejemplo. |
| Subtítulos | Tamaño, color, opacidad, narración, muestra, frases con inicio y fin, mostrar, añadir, eliminar y estimar. Conserva borradores al cambiar de narración. |
| Música, fundidos y volúmenes | Catálogo y archivo local, colores de inicio y final, niveles individuales y generales. |
| Captura | Imagen o vídeo sin audio, ventana o región parcial, previsualización y límites de región. |
| Bloque y audio de vídeo | Guion, idioma, voz, velocidad, archivos, herencia, generar y eliminar con confirmación; activación y volumen del audio de vídeo. |
| Abrir, guardar y sustituir proyecto | ZIP, ruta anterior, destino, reemplazo y confirmación de cambios pendientes. |
| Ayuda e información | Temas del catálogo local, enlaces entre temas e información de licencia. |

## Alcance de las simulaciones

La navegación y los controles operan sobre un montaje de ejemplo en memoria. La captura, la generación de voz, la importación/exportación multimedia, la escucha y los paquetes de IA muestran estados ilustrativos. No se conectan con FFmpeg ni Kokoro. El idioma seleccionado se guarda como preferencia de ejemplo y la interfaz del prototipo permanece en español. Los perfiles y cambios de formularios se pierden al recargar. La integración con el editor y la compatibilidad de proyectos reales quedan para el siguiente hito.

## Verificación

`verify.cjs` comprueba controles de pista, formularios, navegación de configuración, valores compartidos, cancelación, edición de subtítulos, enlaces, confirmaciones, historial de gestos y recorridos desde menús y pistas a 390 × 844. La apertura por API interna complementa los recorridos visibles y comprueba la presencia de los demás diálogos.

Los valores de Proyectos nuevos incluyen deslizadores sincronizados con entrada numérica, tarjetas de resolución, muestras de color, interruptores, vista previa del borrador y restauración por sección. La escucha utiliza señales sintéticas locales.
