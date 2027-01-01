# Inventario de producto y SDLC

Generado con `python3 tools/build_product_inventory.py`. Las especificaciones vigentes describen el contrato registrado. Los cambios archivados conservan su contexto histórico. Un resumen SDLC puede documentar una propuesta, un prototipo o una candidata pendiente.

## Especificaciones vigentes

### [ai-preparation-package](../openspec/specs/ai-preparation-package/spec.md)

4 requisitos y 8 escenarios.

Requisitos
- Paquete de entrada para IA
- Instrucciones transparentes y visuales relevantes
- Visuales informativos en reuniones
- Dos versiones de entrada

Escenarios
- Preparar paquete
- Marca incierta
- Selección visual
- Pantalla compartida
- Información verbal de reunión
- Demostración con movimiento
- Paquete completo
- Reutilizar vídeo

### [application-preferences](../openspec/specs/application-preferences/spec.md)

3 requisitos y 12 escenarios.

Requisitos
- Preferencias por usuario
- Idiomas de interfaz
- Prompts editables

Escenarios
- Primera apertura
- Actualización
- Cambiar valores
- Cambiar idioma durante la edición
- Archivo inválido
- Perfiles anteriores
- Controles de cabecera
- Valores iniciales
- Cambiar idioma
- Etiquetas accesibles
- Editar prompt
- Restaurar prompt

### [application-startup](../openspec/specs/application-startup/spec.md)

1 requisitos y 2 escenarios.

Requisitos
- Inicio local

Escenarios
- Primera petición
- Reejecución del punto de entrada

### [audio-timeline](../openspec/specs/audio-timeline/spec.md)

4 requisitos y 8 escenarios.

Requisitos
- Ondas y límite del audio
- Intervalo de vídeo
- Fade musical
- Música de Pixabay

Escenarios
- Ampliar audio
- Audio no disponible
- Marcar intervalo
- Intervalo inválido
- Sin marcas
- Vídeo corto
- Elegir pista
- URL inválida o descarga fallida

### [captura-pantalla](../openspec/specs/captura-pantalla/spec.md)

2 requisitos y 7 escenarios.

Requisitos
- Captura de una región
- Colocación y persistencia

Escenarios
- Imagen
- Imagen de ventana
- Vídeo
- Vídeo parcial
- Cancelación
- Hueco o visual
- Error

### [content-exchange](../openspec/specs/content-exchange/spec.md)

7 requisitos y 13 escenarios.

Requisitos
- Materiales de intercambio
- Prompt reutilizable
- Importación de bloques
- Paquete de contenido ZIP
- Prompt para paquete ZIP
- Prompt de cortinillas
- Intercambio de roles

Escenarios
- Exportación de contrato
- Preparar contenido
- Contrato válido
- Contrato inválido
- Imagen pendiente
- Paquete de la IA
- Paquete incompleto
- Paquete inseguro
- Preparar la IA
- Preparar contenido
- Importar paquete
- Rechazar roles inválidos
- Exportar secuencia editada

### [direct-media-creation](../openspec/specs/direct-media-creation/spec.md)

3 requisitos y 5 escenarios.

Requisitos
- Entradas separadas
- Prioridad visual
- Apertura al importar sesión

Escenarios
- Nuevo proyecto
- Prioridad inicial
- Imágenes generadas
- ZIP válido
- ZIP inválido

### [editor-architecture](../openspec/specs/editor-architecture/spec.md)

1 requisitos y 4 escenarios.

Requisitos
- Estado de sesión desacoplado de la interfaz

Escenarios
- Sesión inicial
- Vista previa y cursor
- Cambios del editor
- Sin proyecto

### [editor-workspace](../openspec/specs/editor-workspace/spec.md)

6 requisitos y 15 escenarios.

Requisitos
- Marco de edición
- Tema
- Marcas automáticas
- Tres bloques superiores
- Secciones visibles sin proyecto
- Barra de montaje con iconos compactos

Escenarios
- Cambiar tamaño
- Acciones de salida
- Cambiar tema
- Nueva sesión
- Editar montaje
- Marcas manuales
- Generar salida
- Sin proyecto
- Cargar ZIP
- Carga fallida
- Edición de vídeo
- Pantalla inicial atenuada
- Activar proyecto
- Presentación compacta
- Identificar y usar acciones

### [guided-creation](../openspec/specs/guided-creation/spec.md)

3 requisitos y 5 escenarios.

Requisitos
- Posición de miniaturas
- Creación guiada
- Preparación con IA externa

Escenarios
- Clip ancho
- Abrir creación
- Copiar sin visualizar
- Preparar contenido
- Cargar paquete

### [guided-editor](../openspec/specs/guided-editor/spec.md)

26 requisitos y 64 escenarios.

Requisitos
- Pasos visibles
- Información del bloque
- Escala temporal y audio visible
- Edición en el montaje
- Selección múltiple de clips
- Movimiento conjunto
- Marca de inicio
- Enlace magnético
- Selección de música
- Volúmenes independientes
- Empuje en cadena
- Enlace entre bloques
- Barra de marcas de vídeo
- Música inicial
- Importación de música
- Borrado independiente
- Historial de edición
- Descripciones del historial
- Espacio para el historial
- Intervalo automático con música
- Herramientas de montaje
- Acceso a música
- Descripciones rápidas
- Estado de edición y cambios pendientes
- Enlace de voz y subtítulos
- Activación de música

Escenarios
- Proyecto recién importado
- Exportar
- Selección de bloque
- Reducir escala
- Audio pendiente
- Editar un bloque
- Sin proyecto
- Selección acumulada
- Selección rectangular
- Limpiar selección
- Movimiento válido
- Movimiento inválido
- Fijar y recuperar la marca
- Mover un clip enlazado
- Romper y recuperar el enlace
- Movimiento incompatible
- Elegir música
- Descarga fallida
- Guardar niveles
- Ajustar voz
- Ajustar música
- Controles cerrados
- Empuje hacia la derecha
- Empuje hacia la izquierda
- Límite del inicio
- Mover bloques unidos
- Ampliar un bloque unido
- Romper y recuperar el enlace
- Guardar enlaces
- Imagen y voz
- Marcar límites
- Ajuste automático
- Descripción de acciones
- Proyecto nuevo
- Proyecto existente
- Recurso inicial ausente
- Importar audio
- Archivo inválido
- Clip enlazado
- Selección múltiple
- Recuperar borrado
- Límite y nueva edición
- Cambiar de proyecto
- Editar un bloque
- Eliminar varios clips
- Nueva operación
- Reducir ventana
- Música al inicio
- Música al final
- Intervalo manual
- Cambiar zoom
- Acciones de montaje
- Abrir selector
- Cancelar o fallar
- Consultar una descripción
- Acceso asistido
- Recuperar selección y escala
- Cambios pendientes
- Control y movimiento transitivo
- Reconectar y deshacer
- Borrar subtítulos
- Activar y desactivar música
- Música pendiente desactivada
- Preferencia de música guardada

### [help-center](../openspec/specs/help-center/spec.md)

3 requisitos y 3 escenarios.

Requisitos
- Índice de ayuda
- Contenido organizado
- Mantenimiento funcional

Escenarios
- Consultar ayuda sin proyecto
- Abrir un tema
- Modificar una función

### [image-track-import](../openspec/specs/image-track-import/spec.md)

3 requisitos y 11 escenarios.

Requisitos
- Colocación automática
- Imagen independiente
- Carga externa fiable

Escenarios
- Antes del primer clip
- Hueco intermedio
- Sobre un clip
- Sin clip a la derecha
- Track vacío
- Frontera entre vídeo e imagen
- Guardar y abrir
- Archivo inválido
- Fin manual
- Archivo soltado
- Error de carga

### [independent-audio](../openspec/specs/independent-audio/spec.md)

2 requisitos y 3 escenarios.

Requisitos
- Audio más corto que el vídeo
- Estado ocupado

Escenarios
- Cortinilla final
- Recorte sin audio disponible
- Operación en curso

### [live-editor-preview](../openspec/specs/live-editor-preview/spec.md)

12 requisitos y 36 escenarios.

Requisitos
- Inspección y reproducción del montaje
- Composición sincronizada
- Carga y cambio de contenido
- Reproducción de vídeo en el visor
- Reutilización de recursos del visor
- Volumen maestro de vista previa
- Detención desde el botón principal
- Reproducción mixta sincronizada y recuperable
- Transiciones con audio de vídeo
- Salida nativa en Safari
- Continuidad del audio nativo
- Silencio de pistas ocultas

Escenarios
- Inspeccionar antes, dentro y después de las marcas
- Atravesar las marcas
- Pausa y reanudación
- Edición de texto
- Activar un control con el teclado
- Montaje mixto
- Hueco visual y audio corto
- Disolución entre clips
- Cruzar una marca con ajustes de salida
- Edición del montaje
- Recurso ausente
- Buscar durante una carga
- Abrir otro proyecto
- Vídeo recortado
- Vídeo incompatible
- Edición sin cambiar recursos
- Cambio de sesión
- Ajuste de volumen
- Medidor no disponible
- Detener y reanudar
- Transición de vídeo con audio a narración
- Búsqueda bloqueada
- Audio no disponible
- Imagen a vídeo con audio
- Vídeo sin audio a imagen
- Error durante una transición
- Reproducción mixta
- Bloqueo del navegador
- Detención
- Imágenes y narración
- Búsqueda y reanudación
- Bloqueo de salida
- Ocultar durante la reproducción
- Mostrar una pista
- Carga pendiente
- Pista desactivada

### [local-narration](../openspec/specs/local-narration/spec.md)

7 requisitos y 17 escenarios.

Requisitos
- Síntesis opcional
- Trazabilidad de síntesis
- Voz predeterminada según guion
- Estado y generación por bloque
- Narración por bloque
- Guion desactualizado
- Regenerar al cambiar voz general

Escenarios
- Narración española
- Entorno no disponible
- Audio inválido
- Guion inglés
- Elección manual
- Bloque pendiente
- Reabrir bloque pendiente
- Generación de pendientes
- Guion modificado
- Generación múltiple
- Fallo parcial
- Guion editado
- Cambio de voz general
- Selección idéntica
- Fallo parcial y reintento
- Bloques o voces eliminados
- Clip eliminado durante la síntesis

### [operation-progress](../openspec/specs/operation-progress/spec.md)

4 requisitos y 9 escenarios.

Requisitos
- Estado persistente
- Nombre de exportación
- Cancelación de render
- Mensaje de montaje visual

Escenarios
- Operación prolongada
- Error
- Espera sin medida
- Colisión
- Cancelar render activo
- Cancelar durante preparación
- Conservar archivos y montaje
- Finalización concurrente y reintento
- Montaje mixto

### [portable-installation](../openspec/specs/portable-installation/spec.md)

2 requisitos y 8 escenarios.

Requisitos
- Instalación local portable
- Uso portable

Escenarios
- Preparación de voz
- Síntesis sin conexión
- Dependencia ausente
- Preparación de herramientas
- Configuración local
- Subtítulos
- Información
- Actualización

### [preview-cache](../openspec/specs/preview-cache/spec.md)

3 requisitos y 3 escenarios.

Requisitos
- Montaje visible
- Controles de reproducción
- Preparación de imágenes

Escenarios
- Pantalla pequeña
- Navegación
- Imagen nueva

### [profile-cards](../openspec/specs/profile-cards/spec.md)

1 requisitos y 3 escenarios.

Requisitos
- Tarjetas de perfil

Escenarios
- Elegir en paso 2
- Copiar perfil
- Editar y restaurar

### [project-controls](../openspec/specs/project-controls/spec.md)

3 requisitos y 11 escenarios.

Requisitos
- Valores de proyectos nuevos
- Colores de fundido
- Acciones visuales

Escenarios
- Navegar valores
- Voz automática
- Variante y prioridades
- Contrato de sesión
- Voz fija anterior
- Elegir colores
- Colores anteriores e inválidos
- Crear proyecto
- Proyecto abierto
- Sin proyecto
- Abrir y guardar

### [project-management](../openspec/specs/project-management/spec.md)

7 requisitos y 14 escenarios.

Requisitos
- Persistencia de escenas
- Validación previa
- Persistencia temporal
- Proyectos anteriores
- Crear proyecto desde la pantalla inicial
- Apertura y ciclo temporal
- Persistencia de vídeos editados

Escenarios
- Reapertura
- Primer guardado
- Guardado fallido
- Escena incompleta
- Archivo inválido
- Reapertura de edición
- Proyecto de escenas
- Primera carga
- Error de carga
- Nombre repetido
- ZIP inválido
- Finalizar montaje
- Guardar y reabrir
- Proyecto anterior

### [project-panel-layout](../openspec/specs/project-panel-layout/spec.md)

2 requisitos y 5 escenarios.

Requisitos
- Tarjetas compactas
- Espacio de trabajo adaptable

Escenarios
- Ventana amplia
- Ventana estrecha
- Estados de proyecto
- Escritorio
- Altura reducida

### [prompt-hub](../openspec/specs/prompt-hub/spec.md)

2 requisitos y 4 escenarios.

Requisitos
- Centro de prompts
- Montaje visual mixto

Escenarios
- Seleccionar perfil
- Gestionar perfiles
- Montaje mixto
- Recurso inválido

### [pronunciation-dictionary](../openspec/specs/pronunciation-dictionary/spec.md)

2 requisitos y 4 escenarios.

Requisitos
- Sustituciones de voz
- Edición y estado

Escenarios
- Generar con excepciones
- Coincidencias y límites
- Cambiar una entrada
- Escuchar y guardar

### [sequential-session-preparation](../openspec/specs/sequential-session-preparation/spec.md)

3 requisitos y 4 escenarios.

Requisitos
- Pasos de preparación progresivos
- Nombre de la copia ligera
- Preparación de sesiones reutilizable

Escenarios
- Preparar sesión
- Cambiar perfil
- Descargar copia
- Cambiar de perfil

### [session-metadata-import](../openspec/specs/session-metadata-import/spec.md)

1 requisitos y 3 escenarios.

Requisitos
- Edición sobre el original conservado

Escenarios
- Preparar para IA
- Montar metadatos
- Preparación incompatible

### [session-transcript-upload](../openspec/specs/session-transcript-upload/spec.md)

1 requisitos y 3 escenarios.

Requisitos
- Transcripción opcional de sesión

Escenarios
- Archivo válido
- Archivo incompatible
- Cambio de transcripción

### [session-video](../openspec/specs/session-video/spec.md)

1 requisitos y 5 escenarios.

Requisitos
- Creación desde sesión

Escenarios
- Preparar sesión
- Montaje mixto
- Traducción
- Voz generada
- Paquete inválido

### [session-video-preparation](../openspec/specs/session-video-preparation/spec.md)

1 requisitos y 4 escenarios.

Requisitos
- Copia ligera y original

Escenarios
- Preparar copia
- Reutilizar original
- Seleccionar original
- Duración incompatible

### [settings-navigation](../openspec/specs/settings-navigation/spec.md)

2 requisitos y 9 escenarios.

Requisitos
- Navegación de configuración
- Lectura y guardado

Escenarios
- Seleccionar categoría
- Conservar cambios al navegar
- Volver del gestor de perfiles
- Editar instrucciones por separado
- Ventana estrecha
- Leer campos
- Guardar grupos
- Cancelar cambios
- Corregir un error

### [subtitle-join](../openspec/specs/subtitle-join/spec.md)

1 requisitos y 3 escenarios.

Requisitos
- Unión por clic

Escenarios
- Seleccionar y unir
- Primera frase
- Deshacer

### [subtitle-track-controls](../openspec/specs/subtitle-track-controls/spec.md)

2 requisitos y 5 escenarios.

Requisitos
- Activación de pista
- Estilo de texto

Escenarios
- Activar y desactivar
- Abrir un proyecto anterior
- Respetar preferencia guardada
- Ajustar presentación
- Guardar estilo

### [timeline-editor](../openspec/specs/timeline-editor/spec.md)

10 requisitos y 19 escenarios.

Requisitos
- Pistas visuales
- Ajuste con el ratón
- Guion del corte
- Independencia de pistas
- Ajuste magnético de fronteras
- Recolocación de visuales
- Navegación durante edición
- Aviso de enlace bloqueante
- Controles y estado de disolución
- Conexiones visibles entre pistas

Escenarios
- Proyecto organizado
- Ajuste de borde
- Tiempo inválido
- Selección de imagen
- Imagen desplazada
- Mover grupo cerca de otra frontera
- Ajustar bordes izquierda y derecha
- Alejar o cancelar el gesto
- Frontera incompatible
- Mover a un hueco
- Colisión en el destino
- Zoom lejano
- Arrastre al borde
- Movimiento bloqueado
- Controles de barra
- Alternar frontera
- Sin frontera
- Parejas y estados
- Desplazar una pareja

### [timeline-splitting](../openspec/specs/timeline-splitting/spec.md)

3 requisitos y 9 escenarios.

Requisitos
- División de clips editables
- Guion y subtítulos al dividir
- Regeneración independiente de fragmentos

Escenarios
- Cortar y quitar una parte
- Enlace fuera de la marca
- Recortes de voz y subtítulos desplazados
- Frase atravesada
- Edición de una frase dividida
- Voz regenerada demasiado corta
- Borrar selección
- Regenerar un fragmento editado
- Regeneración insuficiente

### [track-control-layout](../openspec/specs/track-control-layout/spec.md)

2 requisitos y 5 escenarios.

Requisitos
- Tarjetas de audio compactas
- Cabeceras de pista alineadas

Escenarios
- Primera fila
- Ajustar niveles
- Espacio reducido
- Acciones de pista
- Geometría del montaje

### [video-clip-editing](../openspec/specs/video-clip-editing/spec.md)

3 requisitos y 9 escenarios.

Requisitos
- Importación e inserción de vídeo
- Pistas y audio de vídeo
- Edición de vídeo

Escenarios
- Inserción sobre un visual
- Inserción en hueco o pista vacía
- Desplazamiento encadenado
- Conflicto irresoluble
- Inserción que cabe en un hueco
- Vídeo sin audio
- Mezcla
- Controles de volumen y activación
- Edición y recuperación

### [video-compression-progress](../openspec/specs/video-compression-progress/spec.md)

2 requisitos y 5 escenarios.

Requisitos
- Avance de preparación del vídeo
- Omisión de compresión

Escenarios
- Compresión en curso
- Preparación terminada
- Error de preparación
- Vídeo ya comprimido
- Compresión predeterminada

### [video-rendering](../openspec/specs/video-rendering/spec.md)

3 requisitos y 10 escenarios.

Requisitos
- Exportación determinista
- Disolución entre imágenes
- Mezcla de música y voz

Escenarios
- Dos escenas completas
- Dos bloques editados
- Salida solo con audio
- Fallo de montaje
- Imágenes consecutivas
- Disolución desactivada
- Separación y reencuentro
- Hueco temporal
- Música corta
- Niveles iniciales

### [visual-editing](../openspec/specs/visual-editing/spec.md)

4 requisitos y 9 escenarios.

Requisitos
- Miniaturas de imagen
- Colores de entrada y salida
- Disolución en los extremos
- Miniatura de vídeo

Escenarios
- Imagen disponible
- Imagen ausente
- Guardar colores
- Proyecto anterior
- Color inválido
- Salida normal
- Intervalo corto
- Vídeo dividido
- Fuente ausente

### [voice-subtitles](../openspec/specs/voice-subtitles/spec.md)

3 requisitos y 13 escenarios.

Requisitos
- Frases vinculadas
- Presentación integrada
- Actualización de frases por síntesis

Escenarios
- Mover o recortar voz
- Movimiento independiente
- Recortes sincronizados
- Editar frases
- Reapertura y salida
- División con desplazamiento independiente
- Frase dividida
- Vista previa y exportación
- Configurar tamaño
- Duración diferente
- Duración igual
- No se puede conservar el ajuste
- Voz dividida con duración insuficiente

## Cambios y evidencias

El estado indica la ubicación de OpenSpec. Consulta cada resumen para conocer las comprobaciones, decisiones y aceptación registradas.

| Cambio | OpenSpec | Registro SDLC |
| --- | --- | --- |
| abrir-zip-directamente | [activo](../openspec/changes/abrir-zip-directamente/proposal.md) | [Resumen](../.sdlc/changes/abrir-zip-directamente/resumen.md) |
| ajustar-colocacion-imagenes | [archivado](../openspec/changes/archive/2026-12-23-ajustar-colocacion-imagenes/proposal.md) | [Resumen](../.sdlc/changes/ajustar-colocacion-imagenes/resumen.md) |
| aligned-track-controls | [archivado](../openspec/changes/archive/2026-12-29-aligned-track-controls/proposal.md) | [Resumen](../.sdlc/changes/aligned-track-controls/resumen.md) |
| apertura-segura-progreso | [activo](../openspec/changes/apertura-segura-progreso/proposal.md) | [Resumen](../.sdlc/changes/apertura-segura-progreso/resumen.md) |
| app-user-settings | [archivado](../openspec/changes/archive/2026-12-29-app-user-settings/proposal.md) | [Resumen](../.sdlc/changes/app-user-settings/resumen.md) |
| arquitectura-editor | [archivado](../openspec/changes/archive/2026-12-25-arquitectura-editor/proposal.md) | [Resumen](../.sdlc/changes/arquitectura-editor/resumen.md) |
| audio-nativo-continuo | [archivado](../openspec/changes/archive/2026-12-28-audio-nativo-continuo/proposal.md) | [Resumen](../.sdlc/changes/audio-nativo-continuo/resumen.md) |
| audio-waveforms-video-range | [archivado](../openspec/changes/archive/2026-12-23-audio-waveforms-video-range/proposal.md) | [Resumen](../.sdlc/changes/audio-waveforms-video-range/resumen.md) |
| audio-y-reproduccion-mixta | [archivado](../openspec/changes/archive/2026-12-28-audio-y-reproduccion-mixta/proposal.md) | [Resumen](../.sdlc/changes/audio-y-reproduccion-mixta/resumen.md) |
| autoplay-project-voice | [archivado](../openspec/changes/archive/2026-12-23-autoplay-project-voice/proposal.md) | [Resumen](../.sdlc/changes/autoplay-project-voice/resumen.md) |
| avance-compresion-video | [archivado](../openspec/changes/archive/2026-12-28-avance-compresion-video/proposal.md) | [Resumen](../.sdlc/changes/avance-compresion-video/resumen.md) |
| barra-iconos-compactos | [archivado](../openspec/changes/archive/2026-12-25-barra-iconos-compactos/proposal.md) | [Resumen](../.sdlc/changes/barra-iconos-compactos/resumen.md) |
| cancel-video-render | [archivado](../openspec/changes/archive/2026-12-23-cancel-video-render/proposal.md) | [Resumen](../.sdlc/changes/cancel-video-render/resumen.md) |
| captura-rapida-pantalla | [archivado](../openspec/changes/archive/2026-12-29-captura-rapida-pantalla/proposal.md) | [Resumen](../.sdlc/changes/captura-rapida-pantalla/resumen.md) |
| centro-prompts-ia | [archivado](../openspec/changes/archive/2026-12-28-centro-prompts-ia/proposal.md) | [Resumen](../.sdlc/changes/centro-prompts-ia/resumen.md) |
| compact-preview-transitions | [archivado](../openspec/changes/archive/2026-12-23-compact-preview-transitions/proposal.md) | [Resumen](../.sdlc/changes/compact-preview-transitions/resumen.md) |
| compact-project-panels | [archivado](../openspec/changes/archive/2026-12-29-compact-project-panels/proposal.md) | [Resumen](../.sdlc/changes/compact-project-panels/resumen.md) |
| controles-audio-pista | [activo](../openspec/changes/controles-audio-pista/proposal.md) | [Resumen](../.sdlc/changes/controles-audio-pista/resumen.md) |
| controles-disolucion | [archivado](../openspec/changes/archive/2026-12-25-controles-disolucion/proposal.md) | [Resumen](../.sdlc/changes/controles-disolucion/resumen.md) |
| creacion-directa-montaje | [archivado](../openspec/changes/archive/2026-12-28-creacion-directa-montaje/proposal.md) | [Resumen](../.sdlc/changes/creacion-directa-montaje/resumen.md) |
| editor-controls-layout | [archivado](../openspec/changes/archive/2026-12-23-editor-controls-layout/proposal.md) | [Resumen](../.sdlc/changes/editor-controls-layout/resumen.md) |
| editor-history-default-music | [archivado](../openspec/changes/archive/2026-12-23-editor-history-default-music/proposal.md) | [Resumen](../.sdlc/changes/editor-history-default-music/resumen.md) |
| editor-unico-cabecera | [activo](../openspec/changes/editor-unico-cabecera/proposal.md) | [Resumen](../.sdlc/changes/editor-unico-cabecera/resumen.md) |
| editor-workspace-layout | [archivado](../openspec/changes/archive/2026-12-23-editor-workspace-layout/proposal.md) | [Resumen](../.sdlc/changes/editor-workspace-layout/resumen.md) |
| empaquetar-ux-rama | [activo](../openspec/changes/empaquetar-ux-rama/proposal.md) | [Resumen](../.sdlc/changes/empaquetar-ux-rama/resumen.md) |
| entrada-ux-versionada | [activo](../openspec/changes/entrada-ux-versionada/proposal.md) | [Resumen](../.sdlc/changes/entrada-ux-versionada/resumen.md) |
| entrega-local | [activo](../openspec/changes/entrega-local/proposal.md) | [Resumen](../.sdlc/changes/entrega-local/resumen.md) |
| escala-regla-adaptable | [activo](../openspec/changes/escala-regla-adaptable/proposal.md) | [Resumen](../.sdlc/changes/escala-regla-adaptable/resumen.md) |
| fix-nicegui-startup | [archivado](../openspec/changes/archive/2026-12-22-fix-nicegui-startup/proposal.md) | [Resumen](../.sdlc/changes/fix-nicegui-startup/resumen.md) |
| guided-video-creation | [archivado](../openspec/changes/archive/2026-12-23-guided-video-creation/proposal.md) | [Resumen](../.sdlc/changes/guided-video-creation/resumen.md) |
| image-track-curtains | [archivado](../openspec/changes/archive/2026-12-23-image-track-curtains/proposal.md) | [Resumen](../.sdlc/changes/image-track-curtains/resumen.md) |
| integrated-help | [archivado](../openspec/changes/archive/2026-12-23-integrated-help/proposal.md) | [Resumen](../.sdlc/changes/integrated-help/resumen.md) |
| intro-outro-curtains | [archivado](../openspec/changes/archive/2026-12-23-intro-outro-curtains/proposal.md) | [Resumen](../.sdlc/changes/intro-outro-curtains/resumen.md) |
| magnetic-block-ripple | [archivado](../openspec/changes/archive/2026-12-23-magnetic-block-ripple/proposal.md) | [Resumen](../.sdlc/changes/magnetic-block-ripple/resumen.md) |
| magnetic-links-background-music | [archivado](../openspec/changes/archive/2026-12-23-magnetic-links-background-music/proposal.md) | [Resumen](../.sdlc/changes/magnetic-links-background-music/resumen.md) |
| mejora-vista-previa-fluida | [archivado](../openspec/changes/archive/2026-12-28-mejora-vista-previa-fluida/proposal.md) | [Resumen](../.sdlc/changes/mejora-vista-previa-fluida/resumen.md) |
| movimiento-visual-miniaturas | [archivado](../openspec/changes/archive/2026-12-25-movimiento-visual-miniaturas/proposal.md) | [Resumen](../.sdlc/changes/movimiento-visual-miniaturas/resumen.md) |
| mvp-video-studio | [archivado](../openspec/changes/archive/2026-12-22-mvp-video-studio/proposal.md) | [Resumen](../.sdlc/changes/mvp-video-studio/resumen.md) |
| navegacion-montaje | [archivado](../openspec/changes/archive/2026-12-25-navegacion-montaje/proposal.md) | [Resumen](../.sdlc/changes/navegacion-montaje/resumen.md) |
| operation-progress | [archivado](../openspec/changes/archive/2026-12-23-operation-progress/proposal.md) | [Resumen](../.sdlc/changes/operation-progress/resumen.md) |
| paquete-entrada-ia | [archivado](../openspec/changes/archive/2026-12-28-paquete-entrada-ia/proposal.md) | [Resumen](../.sdlc/changes/paquete-entrada-ia/resumen.md) |
| paquetes-video-con-y-sin-copia | [archivado](../openspec/changes/archive/2026-12-28-paquetes-video-con-y-sin-copia/proposal.md) | [Resumen](../.sdlc/changes/paquetes-video-con-y-sin-copia/resumen.md) |
| pasos-preparacion-sesion | [archivado](../openspec/changes/archive/2026-12-28-pasos-preparacion-sesion/proposal.md) | [Resumen](../.sdlc/changes/pasos-preparacion-sesion/resumen.md) |
| portable-installation | [archivado](../openspec/changes/archive/2026-12-29-portable-installation/proposal.md) | [Resumen](../.sdlc/changes/portable-installation/resumen.md) |
| posicion-exportar-enlaces | [archivado](../openspec/changes/archive/2026-12-28-posicion-exportar-enlaces/proposal.md) | [Resumen](../.sdlc/changes/posicion-exportar-enlaces/resumen.md) |
| posicion-subtitulo-independiente | [activo](../openspec/changes/posicion-subtitulo-independiente/proposal.md) | [Resumen](../.sdlc/changes/posicion-subtitulo-independiente/resumen.md) |
| preview-with-short-audio | [archivado](../openspec/changes/archive/2026-12-23-preview-with-short-audio/proposal.md) | [Resumen](../.sdlc/changes/preview-with-short-audio/resumen.md) |
| producto-bitacora-pages | [activo](../openspec/changes/producto-bitacora-pages/proposal.md) | [Resumen](../.sdlc/changes/producto-bitacora-pages/resumen.md) |
| project-controls-and-colors | [archivado](../openspec/changes/archive/2026-12-29-project-controls-and-colors/proposal.md) | [Resumen](../.sdlc/changes/project-controls-and-colors/resumen.md) |
| project-file-workflow | [archivado](../openspec/changes/archive/2026-12-23-project-file-workflow/proposal.md) | [Resumen](../.sdlc/changes/project-file-workflow/resumen.md) |
| project-pronunciation | [archivado](../openspec/changes/archive/2026-12-23-project-pronunciation/proposal.md) | [Resumen](../.sdlc/changes/project-pronunciation/resumen.md) |
| rascado-union-subtitulos | [activo](../openspec/changes/rascado-union-subtitulos/proposal.md) | [Resumen](../.sdlc/changes/rascado-union-subtitulos/resumen.md) |
| reparar-importacion-externa | [archivado](../openspec/changes/archive/2026-12-25-reparar-importacion-externa/proposal.md) | [Resumen](../.sdlc/changes/reparar-importacion-externa/resumen.md) |
| salida-nativa-safari | [archivado](../openspec/changes/archive/2026-12-28-salida-nativa-safari/proposal.md) | [Resumen](../.sdlc/changes/salida-nativa-safari/resumen.md) |
| secciones-inactivas | [archivado](../openspec/changes/archive/2026-12-25-secciones-inactivas/proposal.md) | [Resumen](../.sdlc/changes/secciones-inactivas/resumen.md) |
| sesion-sin-video-en-zip | [archivado](../openspec/changes/archive/2026-12-28-sesion-sin-video-en-zip/proposal.md) | [Resumen](../.sdlc/changes/sesion-sin-video-en-zip/resumen.md) |
| sesiones-desde-video | [archivado](../openspec/changes/archive/2026-12-28-sesiones-desde-video/proposal.md) | [Resumen](../.sdlc/changes/sesiones-desde-video/resumen.md) |
| settings-navigation-layout | [archivado](../openspec/changes/archive/2026-12-29-settings-navigation-layout/proposal.md) | [Resumen](../.sdlc/changes/settings-navigation-layout/resumen.md) |
| silenciar-pistas-ocultas | [archivado](../openspec/changes/archive/2027-01-01-silenciar-pistas-ocultas/proposal.md) | [Resumen](../.sdlc/changes/silenciar-pistas-ocultas/resumen.md) |
| single-workspace-editor | [archivado](../openspec/changes/archive/2026-12-23-single-workspace-editor/proposal.md) | [Resumen](../.sdlc/changes/single-workspace-editor/resumen.md) |
| subtitle-links-magnetic-snap | [archivado](../openspec/changes/archive/2026-12-23-subtitle-links-magnetic-snap/proposal.md) | [Resumen](../.sdlc/changes/subtitle-links-magnetic-snap/resumen.md) |
| subtitle-track-controls | [archivado](../openspec/changes/archive/2026-12-23-subtitle-track-controls/proposal.md) | [Resumen](../.sdlc/changes/subtitle-track-controls/resumen.md) |
| subtitulos-linea-compartida | [activo](../openspec/changes/subtitulos-linea-compartida/proposal.md) | [Resumen](../.sdlc/changes/subtitulos-linea-compartida/resumen.md) |
| tarjetas-perfiles-ia | [archivado](../openspec/changes/archive/2026-12-28-tarjetas-perfiles-ia/proposal.md) | [Resumen](../.sdlc/changes/tarjetas-perfiles-ia/resumen.md) |
| timeline-multiselection-playhead | [archivado](../openspec/changes/archive/2026-12-23-timeline-multiselection-playhead/proposal.md) | [Resumen](../.sdlc/changes/timeline-multiselection-playhead/resumen.md) |
| timeline-range-toolbar | [archivado](../openspec/changes/archive/2026-12-23-timeline-range-toolbar/proposal.md) | [Resumen](../.sdlc/changes/timeline-range-toolbar/resumen.md) |
| timeline-visual-editor | [archivado](../openspec/changes/archive/2026-12-23-timeline-visual-editor/proposal.md) | [Resumen](../.sdlc/changes/timeline-visual-editor/resumen.md) |
| transcripciones-documentos | [archivado](../openspec/changes/archive/2026-12-28-transcripciones-documentos/proposal.md) | [Resumen](../.sdlc/changes/transcripciones-documentos/resumen.md) |
| transiciones-mixtas-vista-previa | [archivado](../openspec/changes/archive/2026-12-28-transiciones-mixtas-vista-previa/proposal.md) | [Resumen](../.sdlc/changes/transiciones-mixtas-vista-previa/resumen.md) |
| union-magnetica-clic | [archivado](../openspec/changes/archive/2026-12-31-union-magnetica-clic/proposal.md) | [Resumen](../.sdlc/changes/union-magnetica-clic/resumen.md) |
| ux-guided-editor | [archivado](../openspec/changes/archive/2026-12-23-ux-guided-editor/proposal.md) | [Resumen](../.sdlc/changes/ux-guided-editor/resumen.md) |
| validated-ux-primary | [activo](../openspec/changes/validated-ux-primary/proposal.md) | [Resumen](../.sdlc/changes/validated-ux-primary/resumen.md) |
| video-en-vivo-y-visuales-informativos | [archivado](../openspec/changes/archive/2026-12-28-video-en-vivo-y-visuales-informativos/proposal.md) | [Resumen](../.sdlc/changes/video-en-vivo-y-visuales-informativos/resumen.md) |
| video-importado-cortes | [archivado](../openspec/changes/archive/2026-12-25-video-importado-cortes/proposal.md) | [Resumen](../.sdlc/changes/video-importado-cortes/resumen.md) |
| video-ligero-sesion | [archivado](../openspec/changes/archive/2026-12-28-video-ligero-sesion/proposal.md) | [Resumen](../.sdlc/changes/video-ligero-sesion/resumen.md) |
| video-studio-audio-history-fix | [activo](../openspec/changes/video-studio-audio-history-fix/proposal.md) | [Resumen](../.sdlc/changes/video-studio-audio-history-fix/resumen.md) |
| video-studio-editing-refinements | [activo](../openspec/changes/video-studio-editing-refinements/proposal.md) | [Resumen](../.sdlc/changes/video-studio-editing-refinements/resumen.md) |
| video-studio-header-icon-buttons | [activo](../openspec/changes/video-studio-header-icon-buttons/proposal.md) | [Resumen](../.sdlc/changes/video-studio-header-icon-buttons/resumen.md) |
| video-studio-modern-ui | [activo](../openspec/changes/video-studio-modern-ui/proposal.md) | [Resumen](../.sdlc/changes/video-studio-modern-ui/resumen.md) |
| video-studio-settings-controls | [activo](../openspec/changes/video-studio-settings-controls/proposal.md) | [Resumen](../.sdlc/changes/video-studio-settings-controls/resumen.md) |
| video-studio-track-monitoring | [activo](../openspec/changes/video-studio-track-monitoring/proposal.md) | [Resumen](../.sdlc/changes/video-studio-track-monitoring/resumen.md) |
| video-studio-ux-integration | [activo](../openspec/changes/video-studio-ux-integration/proposal.md) | [Resumen](../.sdlc/changes/video-studio-ux-integration/resumen.md) |
| video-studio-ux-modernization | [activo](../openspec/changes/video-studio-ux-modernization/proposal.md) | [Resumen](../.sdlc/changes/video-studio-ux-modernization/resumen.md) |
| visor-editor-movil | [activo](../openspec/changes/visor-editor-movil/proposal.md) | [Resumen](../.sdlc/changes/visor-editor-movil/resumen.md) |
| vista-previa-cache | [archivado](../openspec/changes/archive/2026-12-28-vista-previa-cache/proposal.md) | [Resumen](../.sdlc/changes/vista-previa-cache/resumen.md) |
| vista-previa-en-vivo | [archivado](../openspec/changes/archive/2026-12-25-vista-previa-en-vivo/proposal.md) | [Resumen](../.sdlc/changes/vista-previa-en-vivo/resumen.md) |
| vista-previa-medios-ligeros | [activo](../openspec/changes/vista-previa-medios-ligeros/proposal.md) | [Resumen](../.sdlc/changes/vista-previa-medios-ligeros/resumen.md) |
| visual-thumbnails-end-fades | [archivado](../openspec/changes/archive/2026-12-23-visual-thumbnails-end-fades/proposal.md) | [Resumen](../.sdlc/changes/visual-thumbnails-end-fades/resumen.md) |
| voice-subtitles | [archivado](../openspec/changes/archive/2026-12-23-voice-subtitles/proposal.md) | [Resumen](../.sdlc/changes/voice-subtitles/resumen.md) |
| volumen-y-stop-vista-previa | [archivado](../openspec/changes/archive/2026-12-28-volumen-y-stop-vista-previa/proposal.md) | [Resumen](../.sdlc/changes/volumen-y-stop-vista-previa/resumen.md) |
| zip-project-onboarding | [archivado](../openspec/changes/archive/2026-12-23-zip-project-onboarding/proposal.md) | [Resumen](../.sdlc/changes/zip-project-onboarding/resumen.md) |

Total de especificaciones vigentes: 41. Cambios OpenSpec: 91. Resúmenes SDLC: 91.
