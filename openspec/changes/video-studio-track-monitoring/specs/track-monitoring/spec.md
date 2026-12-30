## ADDED Requirements
### Requirement: Monitorización de pistas
El ojo de una pista de audio SHALL ocultar y silenciar esa pista durante la vista previa, conservando su volumen y sin detener el reloj.

#### Scenario: Silenciar y restaurar
- **WHEN** la persona apaga y enciende el ojo durante la reproducción
- **THEN** solo cambia el sonido de esa pista, se restaura su nivel anterior y el cursor continúa

### Requirement: Espacio de revisión
La línea temporal SHALL mostrar una escala inicial más amplia y un historial lateral más ancho sin extender el montaje.

#### Scenario: Revisar espacio
- **WHEN** se abre el prototipo y se modifica el zoom
- **THEN** la regla permite navegar por más segundos y el historial conserva su espacio lateral

### Requirement: Acciones de cabecera
La cabecera SHALL mostrar permanentemente Configuración, Idioma, Ayuda, Información y Guía de controles con nombres accesibles.

#### Scenario: Acceder a opciones
- **WHEN** la ventana se estrecha
- **THEN** los botones siguen disponibles y el icono de Configuración conserva tamaño legible

### Requirement: Selección múltiple
Shift y clic SHALL añadir o quitar un clip de la selección sin perder los demás.

#### Scenario: Seleccionar varios
- **WHEN** la persona hace clic en un clip y Shift y clic en otros
- **THEN** los clips quedan seleccionados y se pueden mover juntos

### Requirement: Iconos de volumen
Los controles de volumen de Audio vídeo, Música y Narración SHALL usar un altavoz reconocible y distinto del ojo.

#### Scenario: Distinguir controles
- **WHEN** la persona consulta las cabeceras de pista
- **THEN** el ojo controla silencio y visibilidad y el altavoz abre el volumen


### Requirement: Selección y simulación coherentes
Al ocultar una pista sus clips SHALL salir de la selección. La simulación de exportación SHALL indicar las pistas de audio incluidas.

#### Scenario: Ocultar una selección
- **WHEN** la persona oculta una pista con clips seleccionados
- **THEN** los clips ocultos dejan de estar seleccionados y la simulación omite su audio
