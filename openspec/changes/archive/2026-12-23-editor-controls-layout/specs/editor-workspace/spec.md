# Spec Delta

## MODIFIED Requirements

### Requirement: Marco de edición
La interfaz SHALL mantener un marco centrado de 16:9 con un tamaño mínimo y desplazamiento de toda la aplicación en ventanas pequeñas.

#### Scenario: Cambiar tamaño
- **WHEN** cambia el tamaño de la ventana
- **THEN** el marco conserva 16:9 y permite desplazarse si no cabe

#### Scenario: Acciones de salida
- **WHEN** se abre un proyecto en el editor
- **THEN** Vista previa y Exportar están disponibles junto al bloque de vista previa

## ADDED Requirements

### Requirement: Tres bloques superiores
El editor SHALL distribuir la zona superior en Nuevo proyecto, Proyecto y Vista previa, con el montaje debajo y el historial a su derecha.

#### Scenario: Sin proyecto
- **WHEN** se inicia el editor sin un proyecto cargado
- **THEN** Nuevo proyecto ofrece Abrir ZIP y muestra Editar vídeo deshabilitado, Proyecto está deshabilitado y Vista previa muestra su estado vacío

#### Scenario: Cargar ZIP
- **WHEN** se carga correctamente un ZIP
- **THEN** Proyecto se activa y muestra el título, los ajustes y las acciones disponibles, y Vista previa muestra el contenido correspondiente

#### Scenario: Carga fallida
- **WHEN** el ZIP no se puede importar
- **THEN** se informa del error y se conserva el estado del proyecto anterior

#### Scenario: Edición de vídeo futura
- **WHEN** se consulta Nuevo proyecto en esta versión
- **THEN** Editar vídeo permanece visible y deshabilitado hasta que se implemente esa función
