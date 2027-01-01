# Bitácora y plan de producto de Video Studio

## Propósito

Video Studio permite montar vídeos localmente a partir de imágenes, grabaciones, guiones y narraciones. Su propuesta es reunir preparación, edición, revisión y exportación en un espacio de trabajo que conserva proyectos portables. La generación de contenido con IA se realiza fuera de la aplicación mediante prompts y contratos de intercambio.

La referencia de producto es la versión 1.5.0. El [historial de versiones](../CHANGELOG.md) recoge los cambios visibles por versión. Este plan distingue las capacidades descritas en las especificaciones vigentes de las propuestas futuras. El [inventario SDLC](INVENTARIO-SDLC.md) enlaza cada requisito, escenario y cambio registrado.

## Personas y recorridos

- **Creador de contenido** prepara un guion y sus imágenes con una herramienta externa, importa el paquete, revisa la voz y exporta un vídeo.
- **Editor de sesiones** parte de una grabación, prepara una transcripción y selecciona intervalos y recursos mediante el contrato de sesión.
- **Responsable del montaje** ajusta pistas, sincronización, subtítulos y volumen, revisa la vista previa y guarda un ZIP para continuar más tarde.
- **Mantenedor** revisa contratos y escenarios, prepara cambios con OpenSpec y conserva comprobaciones y decisiones en SDLC.

## Capacidades y evidencias

### 1. Acceso y configuración

Inicio local, instalación en macOS y Windows, preferencias personales, tema, idioma, herramientas y ayuda contextual. La voz automática requiere una arquitectura compatible y recursos preparados. Se puede importar audio.

Fuentes de contrato en openspec/specs: application-startup, portable-installation, application-preferences, settings-navigation y help-center.

### 2. Preparación de contenido

Prompts editables, perfiles, contratos de imágenes y guiones, preparación de sesiones a partir de vídeo, transcripciones y paquetes de intercambio. El usuario lleva los prompts a su herramienta externa y vuelve con los archivos resultantes. La preparación de una copia ligera conserva el vídeo original para el montaje.

Fuentes en openspec/specs: ai-preparation-package, content-exchange, guided-creation, profile-cards, prompt-hub, sequential-session-preparation, session-metadata-import, session-transcript-upload, session-video y session-video-preparation.

### 3. Espacio de edición

El editor reúne recursos, visor, inspector, pistas e historial. Permite importar imágenes y vídeo, capturar una región de pantalla, seleccionar, mover, recortar, dividir y enlazar clips. Las reglas temporales controlan los desplazamientos y los límites. Los proyectos se guardan y abren como ZIP.

Fuentes en openspec/specs: guided-editor, editor-workspace, project-controls, project-panel-layout, track-control-layout, editor-architecture, timeline-editor, timeline-splitting, visual-editing, image-track-import, captura-pantalla, video-clip-editing, project-management y direct-media-creation.

### 4. Voz, música y subtítulos

La narración puede importarse o generarse localmente con Kokoro. El diccionario de pronunciación ajusta lecturas. Las pistas de voz, música y audio de vídeo tienen controles independientes. Los subtítulos se estiman a partir del guion y se pueden ajustar, dividir y unir.

Fuentes en openspec/specs: local-narration, pronunciation-dictionary, audio-timeline, independent-audio, voice-subtitles, subtitle-join y subtitle-track-controls.

### 5. Revisión y salida

El visor reproduce la composición y las pistas activas. La preparación de medios y la caché ayudan a revisar vídeos. La exportación produce MP4 mediante FFmpeg, con resolución e intervalo configurables. Las operaciones muestran progreso y permiten cancelar la generación cuando corresponde.

Fuentes en openspec/specs: live-editor-preview, preview-cache, video-rendering, video-compression-progress y operation-progress.

## Evolución entregada

| Hito | Valor para el usuario | Evidencia |
| --- | --- | --- |
| 1.0 | Editor local, imágenes, guiones, voz y exportación | [Historial](../CHANGELOG.md) |
| 1.1 | Vídeo en la línea temporal, cortes, enlaces y disoluciones | [Historial](../CHANGELOG.md) |
| 1.2 | Vista previa en vivo y reproducción de pistas | [Historial](../CHANGELOG.md) |
| 1.3 | Preparación de sesiones, perfiles y reproducción mejorada | [Historial](../CHANGELOG.md) |
| 1.4 | Preferencias, voces y fundidos configurables | [Historial](../CHANGELOG.md) |
| 1.5 | Editor web integrado, edición de subtítulos y controles de audio | [Historial](../CHANGELOG.md) |

Las etiquetas y notas de versión identifican entregas. Algunas propuestas intermedias documentan prototipos o decisiones sustituidas. Su estado se consulta en el resumen SDLC correspondiente.

## Próximas líneas de trabajo propuestas

Estas líneas son propuestas para priorizar. No tienen fecha ni compromiso de entrega.

1. **Validación de instalación limpia.** Ejecutar instalación y exportación completas en macOS y Windows, incluidas las opciones sin voz. Registrar sistema, arquitectura, resultado y recuperación.
2. **Accesibilidad y teclado.** Revisar navegación por foco, nombres accesibles, contraste y controles de la línea temporal en recorridos reales.
3. **Pruebas de proyectos extensos.** Medir tiempos de apertura, búsqueda y exportación con medios largos. Definir objetivos después de obtener una línea base.
4. **Claridad de la preparación de sesiones.** Evaluar con usuarios el recorrido de vídeo, transcripción y paquete de IA. Priorizar cambios a partir de dificultades observadas.

## Cómo trabaja SDLC en este producto

1. **Definición.** Una ficha registra objetivo, actores, reglas, excepciones y preguntas en .sdlc/changes.
2. **Planificación.** OpenSpec describe propuesta, diseño, requisitos, escenarios y tareas. La revisión funcional comprueba la coherencia antes de construir.
3. **Implementación.** Las tareas se vinculan a código y pruebas. Los ciclos de corrección y las comprobaciones quedan registrados.
4. **Revisión.** La candidata se identifica por su huella. Las pruebas ejecutadas y la matriz de cobertura aportan evidencia al gate.
5. **Cierre y publicación.** La aceptación humana y el archivo conservan la decisión. La publicación y el versionado tienen sus propios registros.

### Ejemplo de decisión

La [instalación portable](../.sdlc/changes/portable-installation/resumen.md) incorporó un instalador desde fuentes, preparación de voz y comprobación de herramientas. Su resumen registra 279 pruebas sin omisiones y una verificación de seis voces en macOS. También deja pendiente una instalación limpia y una exportación real en Windows. La [propuesta archivada](../openspec/changes/archive/2026-12-29-portable-installation/proposal.md) conserva el alcance inicial.

El [prototipo de integración UX](../.sdlc/changes/video-studio-ux-integration/resumen.md) fue sustituido durante la evolución del editor. El registro conserva esa decisión. La integración posterior se documenta en los cambios de [modernización](../.sdlc/changes/video-studio-ux-modernization/resumen.md) y [entrada principal](../.sdlc/changes/validated-ux-primary/resumen.md).

## Demostraciones

Los proyectos sintéticos Atlas de mareas y Energía solar en casa incluyen ilustraciones originales y narraciones de ejemplo. Se pueden abrir desde la aplicación. La página de producto muestra capturas del editor real y ofrece los ZIP.

- [Sitio y galería](../site/index.html)
- [Ejemplo Atlas de mareas](../site/examples/atlas-mareas.zip)
- [Ejemplo Energía solar en casa](../site/examples/energia-solar.zip)

## Mantenimiento

Actualiza este plan cuando cambie el alcance del producto. Regenera el inventario con `python3 tools/build_product_inventory.py`. Las capturas se regeneran siguiendo [la guía de publicación](PUBLICAR-PRODUCTO.md).
