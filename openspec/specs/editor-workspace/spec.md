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
- **WHEN** se abre el editor
- **THEN** los ajustes aparecen a la izquierda, el reproductor centrado arriba y Vista previa y Exportar debajo

### Requirement: Tema
La interfaz SHALL iniciar en modo oscuro y permitir alternar al modo claro durante la sesión.

#### Scenario: Cambiar tema
- **WHEN** se pulsa el selector de tema
- **THEN** la interfaz cambia entre claro y oscuro

#### Scenario: Nueva sesión
- **WHEN** se inicia el editor
- **THEN** el tema inicial es oscuro

### Requirement: Marcas automáticas
El intervalo automático SHALL seguir el primer y último clip de imagen, voz o música hasta una edición manual.

#### Scenario: Editar montaje
- **WHEN** cambian los clips en modo automático
- **THEN** las marcas se recalculan a partir de sus límites

#### Scenario: Marcas manuales
- **WHEN** se modifica una marca manualmente
- **THEN** ambas marcas conservan sus valores y se puede recuperar el modo automático

#### Scenario: Generar salida
- **WHEN** se genera la vista previa o la exportación
- **THEN** ambas usan el intervalo seleccionado y el fade correspondiente
