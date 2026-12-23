# guided-editor Specification

## Purpose
Permite editar bloques y organizar sus pistas desde el editor de montaje.

## Requirements

### Requirement: Pasos visibles
La aplicación SHALL mostrar las pistas debajo de los tres bloques superiores, con el título en Proyecto, los controles directos Abrir proyecto y Guardar proyecto, la vista previa en su bloque y desplazamiento horizontal de la línea de tiempo. Los ajustes locales de herramientas estarán fuera del panel del proyecto.

#### Scenario: Proyecto recién importado
- **WHEN** se importa el contenido o se abre un proyecto
- **THEN** el título, Abrir y Guardar, la vista previa y las pistas están visibles, sin el modal anterior de creación manual

#### Scenario: Exportar
- **WHEN** se pulsa Exportar
- **THEN** se ofrecen la resolución y la exportación del proyecto activo

### Requirement: Información del bloque
La aplicación SHALL abrir un modal al seleccionar un bloque para editar el guion, ajustar la voz y regenerar el audio.

#### Scenario: Selección de bloque
- **WHEN** se selecciona un bloque
- **THEN** sus datos y acciones aparecen juntos en el modal

### Requirement: Escala temporal y audio visible
La aplicación SHALL permitir ampliar y reducir la escala de la línea de tiempo sin modificar los tiempos guardados y mostrar clips de audio solo cuando exista audio asociado.

#### Scenario: Reducir escala
- **WHEN** el usuario reduce el zoom
- **THEN** las barras ocupan menos espacio y conservan sus tiempos

#### Scenario: Audio pendiente
- **WHEN** un bloque carece de audio
- **THEN** su barra de audio no se muestra

### Requirement: Edición en el montaje
La aplicación SHALL permitir editar el guion y generar la narración del bloque seleccionado junto a las pistas.

#### Scenario: Editar un bloque
- **WHEN** se selecciona un bloque y se modifica su guion
- **THEN** las pistas permanecen visibles y el texto se guarda en el bloque

#### Scenario: Sin proyecto
- **WHEN** se abre la aplicación sin proyecto
- **THEN** se muestra el espacio de montaje vacío con la opción de abrir ZIP

### Requirement: Vista previa de imágenes
La aplicación SHALL mostrar la imagen del bloque seleccionado mientras no haya un vídeo de ejemplo actualizado y mostrar el vídeo generado cuando esté disponible. La nueva vista previa SHALL solicitar reproducción automática al finalizar correctamente, sin un clic adicional. Si el navegador impide la reproducción con sonido, se intentará reproducir silenciada y se informará.

#### Scenario: Imagen antes del vídeo
- **WHEN** se selecciona una imagen sin vista previa de vídeo actualizada
- **THEN** la vista previa muestra esa imagen

#### Scenario: Reproducción automática
- **WHEN** termina correctamente una nueva vista previa del montaje actual
- **THEN** se solicita autoplay una sola vez, conservando los controles de reproducción

#### Scenario: Vista previa cancelada o refresco posterior
- **WHEN** se cancela la generación o se refresca el visor sin generar otra vista previa
- **THEN** no se inicia automáticamente otra reproducción

### Requirement: Selección múltiple de clips
La aplicación SHALL permitir añadir clips con Shift y clic y seleccionar por intersección al mantener Shift y arrastrar desde un hueco.

#### Scenario: Selección acumulada
- **WHEN** se pulsa Shift y se hace clic en otro clip
- **THEN** ambos clips quedan seleccionados

#### Scenario: Selección rectangular
- **WHEN** se mantiene Shift y el botón del ratón y se arrastra desde un hueco
- **THEN** el rectángulo añade los clips que intersecta y la selección permanece al soltar

#### Scenario: Limpiar selección
- **WHEN** se hace clic sin Shift en un hueco
- **THEN** se elimina la selección

### Requirement: Movimiento conjunto
La aplicación SHALL desplazar los clips seleccionados con el ratón o las flechas y conservar las distancias relativas.

#### Scenario: Movimiento válido
- **WHEN** se arrastra un clip seleccionado o se pulsa una flecha con el timeline enfocado
- **THEN** todos los clips seleccionados se desplazan el mismo número de fotogramas

#### Scenario: Movimiento inválido
- **WHEN** el desplazamiento produce tiempos negativos o solapamientos en una pista
- **THEN** se conservan los tiempos anteriores de todos los clips

### Requirement: Marca de inicio
La aplicación SHALL mostrar una línea vertical bajo el cursor y fijar una marca temporal al hacer clic en el timeline.

#### Scenario: Fijar y recuperar la marca
- **WHEN** se hace clic en una posición temporal y se reabre el proyecto
- **THEN** la marca aparece en el fotograma guardado sin iniciar la reproducción

### Requirement: Enlace magnético
La aplicación SHALL enlazar inicialmente la imagen y la voz de cada bloque y mostrar un símbolo que permita cambiar el enlace.

#### Scenario: Mover un clip enlazado
- **WHEN** se mueve la imagen o la voz de un bloque enlazado
- **THEN** ambos clips se desplazan la misma cantidad sin exigir seleccionarlos juntos

#### Scenario: Romper y recuperar el enlace
- **WHEN** se pulsa el símbolo de enlace
- **THEN** el bloque alterna entre movimiento independiente y conjunto y conserva el estado al reabrir

#### Scenario: Movimiento incompatible
- **WHEN** el movimiento enlazado produce un solapamiento
- **THEN** se conservan las posiciones anteriores de ambos clips

### Requirement: Selección de música
La aplicación SHALL mostrar una tercera pista de música y permitir escuchar muestras de 20 segundos de opciones de Pixabay antes de descargar la elegida.

#### Scenario: Elegir música
- **WHEN** se escucha una muestra y se confirma una opción
- **THEN** se descarga el original al proyecto y aparece en la pista de música con su procedencia

#### Scenario: Descarga fallida
- **WHEN** Pixabay no responde o el archivo no contiene audio válido
- **THEN** se informa del error y se conserva la música anterior

### Requirement: Volúmenes independientes
La aplicación SHALL ofrecer botones junto a las pistas de voz y música que abren un modal de ajuste independiente entre 0 y 100 %, con valores iniciales de 100 % y 20 % respectivamente.

#### Scenario: Guardar niveles
- **WHEN** se cambian los niveles y se reabre el proyecto
- **THEN** se recuperan los valores guardados

#### Scenario: Ajustar voz
- **WHEN** se abre el botón de voz y se cambia su volumen
- **THEN** se actualiza la voz, se conserva la música y el cambio admite deshacer

#### Scenario: Ajustar música
- **WHEN** se abre el botón de música y se cambia su volumen
- **THEN** se actualiza la música, se conserva la voz y el cambio admite deshacer

#### Scenario: Controles cerrados
- **WHEN** no hay un modal de volumen abierto
- **THEN** los deslizadores de volumen permanecen ocultos

### Requirement: Empuje en cadena
La aplicación SHALL desplazar los bloques afectados en la dirección del movimiento o de la ampliación para evitar solapamientos.

#### Scenario: Empuje hacia la derecha
- **WHEN** un bloque invade uno situado a su derecha
- **THEN** el vecino se desplaza y empuja a los siguientes si es necesario

#### Scenario: Empuje hacia la izquierda
- **WHEN** un bloque invade uno situado a su izquierda
- **THEN** el vecino y los anteriores se desplazan hasta dejar espacio

#### Scenario: Límite del inicio
- **WHEN** el empuje llevaría un bloque antes del fotograma cero
- **THEN** se limita el desplazamiento y se conservan los tiempos válidos

### Requirement: Enlace entre bloques
La aplicación SHALL permitir unir y separar bloques consecutivos mediante un símbolo en su frontera vertical.

#### Scenario: Mover bloques unidos
- **WHEN** se mueve un bloque con un enlace activo
- **THEN** los bloques unidos se desplazan juntos y conservan el contacto

#### Scenario: Ampliar un bloque unido
- **WHEN** se cambia el borde de un bloque unido a su vecino
- **THEN** el vecino conserva el contacto y los siguientes se desplazan si hace falta

#### Scenario: Romper y recuperar el enlace
- **WHEN** se rompe el enlace y después se recupera con un vecino elegido
- **THEN** los bloques pueden moverse por separado y al recuperar el enlace sus bordes quedan pegados

#### Scenario: Guardar enlaces
- **WHEN** se reabre el proyecto
- **THEN** se recuperan los enlaces y los tiempos resultantes

#### Scenario: Imagen y voz
- **WHEN** se desplaza un bloque con su enlace de imagen y voz activo
- **THEN** imagen y voz mantienen su posición relativa

### Requirement: Barra de marcas de vídeo
El editor SHALL mostrar las acciones de inicio, fin y ajuste automático mediante iconos sobre las pistas, con descripciones accesibles.

#### Scenario: Marcar límites
- **WHEN** se pulsa el icono de inicio o fin
- **THEN** se aplica la marca correspondiente al cursor y se conserva el intervalo

#### Scenario: Ajuste automático
- **WHEN** se pulsa el icono de ajuste automático
- **THEN** el intervalo vuelve a seguir los clips de imagen y voz

#### Scenario: Descripción de acciones
- **WHEN** el puntero permanece sobre un icono
- **THEN** aparece su descripción y el control dispone de nombre accesible

### Requirement: Música inicial
Los proyectos nuevos SHALL usar el audio local 642002 como música inicial y conservar su procedencia sin solicitar una descarga a Pixabay.

#### Scenario: Proyecto nuevo
- **WHEN** se crea un proyecto
- **THEN** se asigna la pista inicial y se conserva su procedencia

#### Scenario: Proyecto existente
- **WHEN** se abre un proyecto con música elegida
- **THEN** se conserva su elección

#### Scenario: Recurso inicial ausente
- **WHEN** falta el audio local inicial
- **THEN** se informa del problema y se permite importar otro archivo

### Requirement: Importación de música
El modal SHALL ofrecer enlaces a pistas recomendadas de Pixabay, instrucciones para descargarlas y una zona para arrastrar o seleccionar un archivo de audio local.

#### Scenario: Importar audio
- **WHEN** el usuario descarga una pista desde el enlace y arrastra un archivo válido
- **THEN** el editor copia el audio al proyecto y lo utiliza como música

#### Scenario: Archivo inválido
- **WHEN** el archivo no es un audio compatible o no puede leerse
- **THEN** se informa del problema y se conserva la música anterior

### Requirement: Borrado independiente
El editor SHALL eliminar con Delete o Backspace los clips seleccionados y conservar las posiciones de los restantes.

#### Scenario: Clip enlazado
- **WHEN** se elimina una imagen seleccionada enlazada a una voz
- **THEN** desaparece la imagen y la voz permanece en su posición

#### Scenario: Selección múltiple
- **WHEN** se eliminan varios clips seleccionados
- **THEN** solo desaparecen esos clips y los huecos permanecen

### Requirement: Historial de edición
El editor SHALL permitir deshacer y rehacer hasta diez acciones mediante flechas y los atajos Ctrl o Command con Z o Y.

#### Scenario: Recuperar borrado
- **WHEN** se borra un clip y se deshace y rehace la acción
- **THEN** se recupera y vuelve a eliminar sin mover otros clips

#### Scenario: Límite y nueva edición
- **WHEN** se superan diez acciones o se edita después de deshacer
- **THEN** se descarta la acción más antigua o se elimina la rama de rehacer respectivamente

#### Scenario: Cambiar de proyecto
- **WHEN** se abre otro proyecto
- **THEN** el historial empieza vacío

### Requirement: Descripciones del historial
Cada entrada del historial SHALL mostrar un icono de operación y una descripción breve del elemento afectado. El editor SHALL mantener un catálogo central de operaciones y usar texto compacto en la lista.

#### Scenario: Editar un bloque
- **WHEN** se modifica el guion del bloque 2
- **THEN** aparece el icono de edición con una descripción que identifica Bloque 2

#### Scenario: Eliminar varios clips
- **WHEN** se eliminan varios clips
- **THEN** aparece el icono de borrado y una descripción con el tipo de elemento y la cantidad

#### Scenario: Nueva operación
- **WHEN** se incorpora una acción que guarda cambios en el editor
- **THEN** el catálogo y su documentación incluyen su icono y forma de identificar el elemento

### Requirement: Espacio para el historial
El editor SHALL mostrar el historial abajo a la derecha y limitar el desplazamiento de las pistas a su área disponible.

#### Scenario: Reducir ventana
- **WHEN** se reduce la ventana dentro del marco del editor
- **THEN** el historial sigue visible y las pistas se desplazan dentro de su área

### Requirement: Intervalo automático con música
El intervalo automático SHALL incluir los límites de imagen, voz y música.

#### Scenario: Música al inicio
- **WHEN** se desplaza el primer bloque de imagen y voz y la música permanece en cero
- **THEN** el inicio automático permanece en cero

#### Scenario: Música al final
- **WHEN** la música termina después del último bloque
- **THEN** el fin automático incluye la música

#### Scenario: Intervalo manual
- **WHEN** el usuario fija una marca manual
- **THEN** los límites guardados se conservan hasta recuperar el ajuste automático

### Requirement: Herramientas de montaje
El editor SHALL ofrecer botones discretos de lupa para ampliar y reducir la escala sin barra, y las acciones Añadir bloque y Reintentar pendientes en la barra de Montaje.

#### Scenario: Cambiar zoom
- **WHEN** se pulsa una lupa
- **THEN** cambia la escala dentro de sus límites sin modificar los tiempos guardados

#### Scenario: Acciones de montaje
- **WHEN** se pulsa Añadir bloque o Reintentar pendientes
- **THEN** se ejecuta la acción correspondiente del proyecto activo

### Requirement: Acceso a música
El editor SHALL ofrecer Añadir música antes de la pista de música y abrir el selector existente al pulsarlo.

#### Scenario: Abrir selector
- **WHEN** se pulsa Añadir música
- **THEN** se abre el selector de música

#### Scenario: Cancelar o fallar
- **WHEN** se cancela el selector o falla la importación
- **THEN** se conserva la música anterior

### Requirement: Descripciones rápidas
Los botones del editor SHALL mostrar su descripción en un máximo de 500 ms al mantener el puntero encima y disponer de un nombre accesible.

#### Scenario: Consultar una descripción
- **WHEN** el puntero permanece sobre un botón
- **THEN** su descripción aparece en un máximo de 500 ms

#### Scenario: Acceso asistido
- **WHEN** una tecnología de asistencia identifica un botón
- **THEN** dispone de su nombre accesible

### Requirement: Estado de edición y cambios pendientes
La aplicación SHALL incluir en el ZIP la posición del cursor, selección, escala del montaje y resolución de salida, además de todos los parámetros existentes. SHALL advertir antes de sustituir o cerrar una sesión con cambios sin guardar y permitir cancelar el cambio. El historial y la vista previa empiezan de nuevo al abrir.

#### Scenario: Recuperar selección y escala
- **WHEN** se guarda un montaje con clips seleccionados, escala modificada y resolución elegida y se vuelve a abrir
- **THEN** se restauran cursor, selección, escala y resolución junto a los valores del proyecto

#### Scenario: Cambios pendientes
- **WHEN** el montaje cambia después de guardar y se intenta abrir otro o cerrar la página
- **THEN** se advierte antes de perder el trabajo temporal y se permite mantener el montaje

### Requirement: Enlace de voz y subtítulos
El editor SHALL representar por cada narración disponible un grupo seleccionable de subtítulos con un símbolo de enlace independiente del enlace imagen-voz. El enlace estará activo por defecto también al abrir proyectos anteriores. Cambiarlo conservará la posición actual; los movimientos, recortes y cambios de enlace se guardarán y admitirán deshacer/repetir. Los grupos de subtítulos permitirán eliminar la selección conservando la voz.

#### Scenario: Control y movimiento transitivo
- **WHEN** ambas conexiones están activas y se desplaza cualquiera de los tres clips asociados
- **THEN** se conserva la distancia entre imagen, voz y subtítulos; cada conexión se puede desactivar independientemente

#### Scenario: Reconectar y deshacer
- **WHEN** se desplaza un grupo separado, se recupera el enlace y se deshace la acción
- **THEN** se conserva la posición al reconectar y se recupera el estado precedente al deshacer

#### Scenario: Borrar subtítulos
- **WHEN** se borra un grupo de subtítulos seleccionado
- **THEN** se conserva el audio y el resto de clips y se puede deshacer

### Requirement: Activación de música
La pista de música SHALL comenzar activada y ofrecer el mismo icono de activación que la pista de subtítulos. Su estado SHALL guardarse, admitir deshacer y respetarse en la vista previa y exportación. Desactivar la pista conserva su recurso, posiciones, volumen y límites de montaje y omite la mezcla y validación de su audio para la salida.

#### Scenario: Activar y desactivar música
- **WHEN** se pulsa el icono de música y se genera la salida
- **THEN** la música se incluye solo al estar activa y conserva sus ajustes para reactivarla

#### Scenario: Música pendiente desactivada
- **WHEN** una música pendiente está desactivada
- **THEN** no impide exportar las demás pistas válidas

#### Scenario: Preferencia de música guardada
- **WHEN** se guarda y reabre un proyecto con la música desactivada
- **THEN** se recupera el estado y los proyectos anteriores sin preferencia tienen música activada
