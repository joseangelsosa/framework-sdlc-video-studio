# editor-workspace Specification

## Purpose
Organiza el espacio del editor y sus controles de salida de vídeo.

## Requirements

### Requirement: Marco de edición
La interfaz SHALL mantener un marco centrado de 16:9 con un tamaño mínimo y desplazamiento de toda la aplicación en ventanas pequeñas.
#### Scenario: Cambiar tamaño
- **WHEN** cambia el tamaño de la ventana
- **THEN** el marco conserva 16:9 y permite desplazarse si no cabe
#### Scenario: Acciones de salida
- **WHEN** se abre un proyecto en el editor
- **THEN** Exportar se muestra a la derecha del transporte del visor

### Requirement: Tema
La interfaz SHALL iniciar en modo oscuro sin preferencia guardada y recuperar el tema elegido en aperturas posteriores.
#### Scenario: Cambiar tema
- **WHEN** se pulsa el selector de tema
- **THEN** la interfaz cambia entre claro y oscuro y guarda la elección
#### Scenario: Nueva sesión
- **WHEN** se inicia el editor
- **THEN** se usa el tema guardado o el oscuro si no existe preferencia

### Requirement: Marcas automáticas
El intervalo automático SHALL seguir los límites de los clips activos pertinentes de imagen, vídeo, voz y música hasta una edición manual.

#### Scenario: Editar montaje
- **WHEN** cambian los clips en modo automático
- **THEN** las marcas se recalculan a partir de sus límites

#### Scenario: Marcas manuales
- **WHEN** se modifica una marca manualmente
- **THEN** ambas marcas conservan sus valores y se puede recuperar el modo automático

#### Scenario: Generar salida
- **WHEN** se exporta el vídeo
- **THEN** el MP4 usa el intervalo seleccionado y el fade correspondiente

### Requirement: Tres bloques superiores
El editor SHALL distribuir la zona superior en Nuevo proyecto, Proyecto y Vista previa, con el montaje debajo y el historial a su derecha.

#### Scenario: Sin proyecto
- **WHEN** se inicia el editor sin un proyecto cargado
- **THEN** Nuevo proyecto permite crear desde imágenes y guion, editar vídeo o abrir un proyecto. Proyecto, Vista previa y Montaje se muestran atenuados

#### Scenario: Cargar ZIP
- **WHEN** se carga correctamente un ZIP
- **THEN** Proyecto se activa y muestra el título, los ajustes y las acciones disponibles, y Vista previa muestra el contenido correspondiente

#### Scenario: Carga fallida
- **WHEN** el ZIP no se puede importar
- **THEN** se informa del error y se conserva el estado del proyecto anterior

#### Scenario: Edición de vídeo
- **WHEN** se pulsa Editar vídeo
- **THEN** se crea un proyecto vacío y se habilita el montaje para importar vídeo e imágenes

### Requirement: Secciones visibles sin proyecto
El editor SHALL conservar visibles Proyecto, Vista previa y Montaje con apariencia atenuada y controles inactivos cuando no haya proyecto. Nuevo proyecto SHALL permanecer disponible.

#### Scenario: Pantalla inicial atenuada
- **WHEN** se abre el editor sin proyecto
- **THEN** las tres secciones conservan su estructura atenuada y Montaje muestra pistas vacías sin aceptar acciones ni archivos

#### Scenario: Activar proyecto
- **WHEN** se crea o abre un proyecto
- **THEN** las secciones recuperan su aspecto y controles normales

### Requirement: Barra de montaje con iconos compactos
La barra SHALL mostrar las acciones mediante iconos pequeños sin texto visible, con nombres accesibles y ayuda al pasar el puntero.

#### Scenario: Presentación compacta
- **WHEN** se muestra Montaje
- **THEN** los botones de acción tienen el tamaño de los controles de pista y no muestran texto visible

#### Scenario: Identificar y usar acciones
- **WHEN** se pasa el puntero sobre un icono o se activa
- **THEN** se identifica su nombre y se conserva la acción y su disponibilidad según el proyecto
