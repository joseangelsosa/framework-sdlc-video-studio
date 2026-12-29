# Alcance funcional · Video Studio

## Orientación aprobada

Video Studio será una aplicación independiente para construir vídeos a partir de imágenes, guiones y narraciones. Las imágenes y los guiones se generan con herramientas externas siguiendo prompts y contratos definidos por la aplicación. El audio se importará inicialmente. El montaje será fundamentalmente determinista. No se integrará un LLM para generar contenidos. Kokoro TTS podrá evaluarse después como integración de esta aplicación.

Python, NiceGUI y FFmpeg fueron aprobados para el MVP. Kokoro se integra como herramienta local opcional de narración mediante el entorno existente en `tts-evaluation`.

## Primer MVP aprobado

1. Crear y guardar un proyecto con título y una lista ordenada de escenas.
2. Asociar a cada escena una imagen, su texto de guion y una narración importada o generada localmente con Kokoro.
3. Preparar prompts y contratos de intercambio para generar imágenes y guiones con herramientas externas. Permitir consultar o exportar esos materiales.
4. Validar entradas y comunicar archivos ausentes, formatos incompatibles y escenas incompletas.
5. Montar las escenas en el orden indicado usando la duración de cada narración. Exportar un vídeo local y mostrar el resultado o el error de exportación.
6. Reabrir el proyecto y conservar las referencias y el orden de las escenas.

## Escenarios de aceptación

- Dos escenas completas producen un vídeo en el mismo orden y con sus narraciones correspondientes.
- Una escena sin imagen o audio impide exportar y muestra qué falta.
- Reabrir un proyecto conserva las escenas y permite repetir el montaje con las mismas entradas y ajustes.
- Los prompts y contratos exportados identifican los campos requeridos para importar los contenidos externos.

## Decisiones aprobadas

- Primera interfaz local con NiceGUI y lógica de montaje en Python y FFmpeg.
- Salida inicial MP4, 1920 × 1080 y 30 fps, con vídeo H.264 y audio AAC.
- Ajustar imágenes al lienzo conservando proporciones y añadiendo bandas cuando sea necesario.
- Una narración por escena. La duración de la escena coincide con la del audio.

## Fuera del primer MVP

Generación interna con LLM, edición avanzada de audio, transiciones complejas, publicación remota y colaboración multiusuario. La síntesis se limita a la integración local opcional con Kokoro.

## Ampliación aprobada del editor

La línea de tiempo permite mover y recortar imágenes y narraciones en pistas independientes y consultar el guion de cada bloque. Los elementos de una misma pista no se solapan. Los huecos se montan como negro o silencio.

La aplicación muestra un prompt y un contrato JSON para generar imágenes y guiones con una IA externa. Permite importar los bloques y generar un WAV con Kokoro por bloque. Los tiempos se ajustan inicialmente a la duración de la narración.

La pantalla inicial acepta un ZIP con el contrato JSON y sus imágenes. Crea un proyecto local nuevo y comunica los archivos ausentes o incompatibles antes de guardarlo.

El visor en vivo muestra el montaje desde el cursor y permite reproducir o pausar con Espacio. La exportación final usa 1280 × 720 por defecto y permite 1024 × 576, 854 × 480 y 640 × 360. El archivo exportado usa MP4 con H.264 y AAC.

El editor permite seleccionar varios clips con Shift y clic o con un rectángulo dibujado desde un hueco. La selección se mueve con el ratón o las flechas y se limpia al pulsar un hueco. Una línea sigue el cursor y un clic fija una marca temporal que se guarda con el proyecto para una futura reproducción desde ese punto.

La imagen y la voz de cada bloque empiezan enlazadas para su movimiento conjunto. Un símbolo permite romper o recuperar el enlace. Una tercera pista admite música de fondo importada desde el equipo. Los niveles iniciales de voz y música son 100% y 20%.

Los bloques consecutivos que se tocan pueden mantener un enlace en su frontera. Al moverlos o ampliar un borde, los vecinos afectados se desplazan en la dirección del gesto hasta encontrar espacio. El símbolo de frontera permite romper el enlace o recuperarlo acercando los bloques. El movimiento se limita al inicio de la línea de tiempo.

## Ondas e intervalo de salida

Las pistas de voz y música muestran las ondas del audio disponible. Al redimensionar un clip se indica el final del archivo original. La música puede repetirse si el montaje supera su duración.

El cursor permite fijar el inicio y el fin del vídeo con controles independientes. Las marcas se guardan en el proyecto y delimitan la exportación. Sin marcas se utiliza todo el montaje. La música se desvanece durante los dos últimos segundos de la salida, o durante el intervalo disponible si es más corto.

El selector ofrece enlaces del catálogo de `video_studio/pixabay_music.json` y una búsqueda en Pixabay. El usuario descarga el audio desde el navegador y lo arrastra al modal o lo selecciona desde el equipo. El editor valida el archivo y lo copia al proyecto.

## Espacio de edición

El visor mantiene una relación 16:9 centrada. El editor se adapta a la ventana y el montaje ocupa el espacio vertical restante en escritorio. En ventanas pequeñas los paneles se reorganizan y la aplicación permite desplazamiento. La zona superior contiene Nuevo proyecto, Proyecto y Vista previa. Nuevo proyecto muestra tarjetas cuadradas compactas para crear con IA, crear desde imágenes, editar manualmente o abrir un proyecto. Proyecto muestra tarjetas cuadradas de menor tamaño para guardar y configurar voz, pronunciación, fundidos, subtítulos y música. Volúmenes reúne los niveles independientes de voz, música y audio de vídeo. Los nombres de las pistas se alinean a la izquierda y sus acciones a la derecha. Estas acciones se activan al cargar un proyecto válido. Los controles de reproducción en vivo y Exportar aparecen junto al visor. Debajo se sitúan el montaje y el historial a la derecha.

El montaje ofrece lupas para ajustar la escala, botones de volumen junto a las pistas y acceso a Añadir música junto a su pista. Los niveles se ajustan en modales independientes. Añadir bloque y Reintentar pendientes se encuentran en la barra de Montaje. Las descripciones de sus botones aparecen en un máximo de 500 ms.

## Historial y borrado

Los proyectos nuevos copian Corporate Background Music 642002 desde la carpeta media del repositorio. Los proyectos existentes conservan su música. Si falta el recurso inicial, el usuario puede importar otro audio.

Delete y Backspace eliminan los clips seleccionados sin mover los restantes, aunque estén enlazados. El historial de la sesión conserva hasta diez acciones y permite deshacer y rehacer con las flechas de la interfaz o Ctrl o Command con Z o Y. La lista se muestra abajo a la derecha y las pistas se desplazan dentro de su espacio.

Cada acción del historial muestra un icono y una descripción del elemento afectado. El catálogo se mantiene en [HISTORIAL-OPERACIONES.md](HISTORIAL-OPERACIONES.md).

La primera apertura comienza en modo oscuro y español. La cabecera permite cambiar tema e idioma y conserva la elección por usuario. Las marcas automáticas siguen los límites de los clips de imagen, voz y música. Al marcar manualmente un límite se conservan ambos valores hasta recuperar el ajuste automático. La exportación usa el intervalo marcado y el fundido musical final. El visor recorre todo el montaje sin aplicar ese fundido.

## Configuración de aplicación

La cabecera ofrece configuración junto al tema y al idioma ES y EN. Cada usuario puede guardar rutas de herramientas y carpetas, valores iniciales de proyectos y preparación, y editar prompts. Los ajustes del proyecto guardado y el idioma indicado por un contrato de sesión conservan su valor.

Proyectos nuevos organiza sus valores en Vídeo, Audio, Subtítulos y Narración. El idioma automático usa una voz y velocidad configurables para español y para inglés. Se puede elegir la variante estadounidense o británica.

Los archivos personales se inicializan desde los incluidos cuando faltan. Una actualización conserva cada archivo existente y usa los valores incluidos para claves nuevas ausentes. Los catálogos de idioma contienen etiquetas y ayuda. Los prompts editables se combinan con los datos del contrato generado.

## Miniaturas y fundidos del vídeo

Los clips de imagen muestran una miniatura proporcional. Si falta el archivo se conserva la etiqueta del bloque. Los controles Fundidos permiten elegir colores RGB independientes para inicio y final, tanto en las preferencias de proyectos nuevos como en el proyecto abierto. Ambos colores son negros por defecto, también al abrir proyectos anteriores sin colores.

La exportación disuelve desde el color inicial y hacia el final durante un máximo de medio segundo por extremo. Los fundidos se limitan a la mitad del intervalo disponible y conservan la duración del montaje. Una salida de un fotograma usa el color inicial.

## Creación guiada desde imágenes y guion

La acción Crear vídeo desde imágenes y guion abre un modal con instrucciones y copia directa del prompt y del JSON de ejemplo. La IA del usuario debe aclarar el objetivo y los materiales disponibles antes de preparar el ZIP. El control de carga aparece a la derecha en pantallas amplias. Las miniaturas de la línea de tiempo se alinean a la izquierda de cada bloque.

## Cortinillas desde el track de imágenes

Se puede arrastrar una imagen externa al track de imágenes o usar su botón de carga en el cursor. Si se suelta antes del primer visual, rellena desde el inicio del vídeo. En un hueco posterior comienza al terminar el visual anterior y termina donde empieza el siguiente visual. Si se suelta sobre un visual, se coloca al terminar el último. Sin visual a la derecha comienza al terminar el último y dura dos segundos. En un track vacío se conserva la posición de suelta y dura dos segundos.

Las cortinillas se guardan sin voz ni guion. Si superan el fin manual de salida, la marca se amplía para incluirlas.

## Audio independiente de la imagen

El visor en vivo y la exportación mantienen la duración del intervalo visual aunque la voz termine antes. El tramo restante queda en silencio si no hay otra pista de audio. Un recorte de voz situado después del archivo fuente también produce silencio.


## Archivos de proyecto y recursos temporales

El montaje se guarda mediante el icono de disco en un único ZIP cuyo nombre propuesto es el título del vídeo y cuya carpeta predeterminada es `~/Documents/Video Studio/`, que se crea al primer guardado. El archivo incluye un JSON versionado con el estado completo del proyecto, referencias de recursos y selección, escala de la línea de tiempo y resolución de salida, además de las imágenes, narraciones y música referenciadas. El icono de carpeta permite abrirlo. El ZIP de creación guiada desde imágenes y guion sigue siendo el material de partida.

La copia de trabajo automática y las vistas previas residen en un espacio temporal de sesión. Se liberan al cambiar de proyecto o cerrar la sesión. Si hay cambios pendientes se avisa antes de descartar el montaje. Los ZIP guardados, los proyectos anteriores y los vídeos exportados se conservan; los MP4 se guardan en `workspace/exports/`. El panel Proyecto y ajustes se sustituye por los iconos de apertura y guardado, y la configuración local de herramientas se accede desde la cabecera. Los proyectos anteriores pueden abrirse desde su JSON y se copian al espacio temporal.


## Enlaces de subtítulos y ajuste magnético

Cada narración dispone de un grupo de subtítulos enlazado inicialmente a la voz para el movimiento. La conexión es independiente del enlace imagen-voz. Si se separa, la voz y sus subtítulos pueden desplazarse de forma independiente; los recortes siguen sincronizados y los tiempos de las frases se expresan sobre el audio original. Al recuperar el enlace se conserva la posición relativa. El estado se guarda en el archivo de proyecto y se incluye en el historial.

Al mover clips, incluida una selección, o arrastrar un borde izquierdo o derecho, se indica con una guía vertical una frontera próxima de otro elemento visible. Si el ajuste es válido, al soltar ambos bordes coinciden en el mismo fotograma. Alejar el puntero o cancelar el gesto retira la guía; se conservan las restricciones y conexiones existentes.

Los subtítulos y la música están activos por defecto. Cada pista dispone de un icono de activación independiente que controla su inclusión en vista previa y exportación, conserva el estado explícito al reabrir y admite deshacer. Desactivar música conserva los recursos, tiempos y volumen de la pista.

## Cancelación de exportación

La barra inferior incluye Cancelar mientras se está exportando un vídeo. La operación se detiene, se liberan sus archivos temporales y se conservan el montaje y las exportaciones completas. El montaje permanece disponible y se puede repetir la generación al finalizar la cancelación.

## Reproducción automática y regeneración general de voz

El visor inspecciona el fotograma del cursor y reproduce el montaje completo con Espacio o Reproducir. Al pausar conserva la posición. Los campos y controles conservan su interacción con Espacio. Los recursos se preparan bajo demanda y un fallo permite buscar otra posición. Al confirmar una voz general diferente se inicia un lote para todos los bloques de Kokoro y pendientes respetando las preferencias específicas de cada bloque y conservando los audios importados anteriores. Si cambia la duración de la narración, las frases manuales se reajustan sin modificar el texto; las automáticas se recalculan, conservando el estilo y los enlaces. Los bloques que fallen conservan los recursos anteriores y se pueden reintentar.

## Vídeo importado y cortes

Editar vídeo crea un proyecto vacío. También se puede arrastrar un vídeo por operación a la pista visual de un proyecto existente. Imágenes y vídeos comparten una pista sin superposición. La inserción se pega al visual anterior o al inicio y desplaza los clips que colisionan con sus enlaces. Un conflicto irresoluble cancela la inserción completa.

El audio del vídeo tiene una pista compartida con controles de activación y volumen por pista y clip. Si el vídeo carece de audio se crea silencio enlazado. La música permanece abajo. Los cortes conservan intervalos de origen y enlaces; borrar la selección deja huecos. Cada fragmento conserva su guion independiente y puede regenerar su voz manteniendo el intervalo y la posición. Si la voz nueva es insuficiente se conserva la anterior y se avisa.

Las disoluciones entre visuales contiguos están activas por defecto y se pueden desactivar por pareja de fragmentos. Duran hasta medio segundo sin alterar la duración del montaje. Los cortes de audio son exactos. El visor en vivo y la exportación respetan los intervalos de clips y las disoluciones configuradas.

## Creación desde sesiones grabadas

Editar vídeo con prompt de IA conserva el original y genera una copia ligera MP4 para analizar con una IA externa. La persona puede añadir una transcripción, referencias y un logo. El paquete para la IA incluye el prompt y la copia ligera. El modal permanece abierto durante la preparación y se cierra al importar correctamente la respuesta.

El ZIP de respuesta contiene session.json y las imágenes de apertura y cierre. El contrato versión 2 conserva el identificador y la duración de la preparación. El importador aplica los intervalos al original y rechaza una respuesta de otra preparación. El original permanece disponible si la importación falla.

Si coinciden los idiomas, cada fragmento puede conservar el audio original o usar un guion. Si difieren, la IA traduce el guion y el montaje silencia el audio original. La voz local admite es, en-US y en-GB. Las narraciones se ajustan al intervalo reservado. Los guiones demasiado largos requieren edición antes de regenerar.

El importador también admite el contrato anterior con vídeo. El nuevo flujo del modal utiliza siempre el original conservado.

## Centro de prompts con apoyo de IA

Editar vídeo con prompt de IA reúne los perfiles de demo corta y larga, formación, reunión, resumen de grabación y guía paso a paso. Crear vídeo desde imágenes y guion tiene una entrada independiente para su propio perfil. La persona puede editar instrucciones, restaurar los perfiles incluidos, crear otros e importar o exportar perfiles JSON. Los perfiles se guardan en la instalación local. La aplicación añade las reglas del contrato de intercambio.

El contrato de sesión versión 3 permite elegir por segmento un clip del original, una captura por tiempo o una imagen generada incluida en el ZIP. Las capturas se extraen localmente. El original y el audio conservan los tiempos de la grabación. Se mantienen los contratos anteriores.

Los perfiles se muestran como tarjetas en el centro y en el paso 2 de preparación de sesiones. Elegir actualiza el prompt activo. Copiar guarda un perfil independiente y muestra su tarjeta. Cada tarjeta ofrece edición, exportación y restauración cuando corresponde.

En la preparación de sesiones se elige la prioridad visual. Por defecto se usan capturas y clips del original y se solicita autorización para generar imágenes si falta material. La opción de imágenes generadas prioriza ilustraciones pertinentes y conserva evidencias del vídeo cuando son necesarias.

## Captura rápida de pantalla

La barra de Montaje ofrece Capturar pantalla. La persona elige imagen, inicialmente seleccionada, o vídeo sin audio. El navegador solicita compartir una pantalla, ventana o pestaña en un contexto seguro o localhost. Sobre la vista de la superficie se delimita una región rectangular. Al soltar se inserta una imagen de dos segundos o comienza la grabación. Detener inserta el vídeo y Cancelar descarta la captura.

La posición corresponde al último punto señalado en la pista visual o al cursor del montaje. Dentro de un visual se utiliza su frontera más cercana. Los clips que colisionan se desplazan con sus enlaces. Los permisos denegados, la interrupción de la superficie y los errores de carga conservan el montaje. El guardado habitual incluye los recursos capturados.

En imagen, una ventana compartida se captura directamente. En vídeo completo, la grabación empieza al compartir la superficie. En vídeo parcial se ajustan las cuatro esquinas o se desplaza el marco y se confirma antes de grabar.
