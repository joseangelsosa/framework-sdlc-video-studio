# guided-creation Specification

## Purpose
Guía la creación de proyectos con una IA externa y paquetes de contenido.

## Requirements

### Requirement: Posición de miniaturas
El editor SHALL alinear la imagen del clip a la izquierda conservando sus proporciones y controles.
#### Scenario: Clip ancho
- **WHEN** la imagen ocupa menos ancho que el clip
- **THEN** aparece a la izquierda del bloque

### Requirement: Creación guiada
La acción SHALL llamarse Crear vídeo desde imágenes y guion y abrir un modal con instrucciones a la izquierda y carga ZIP a la derecha en pantallas amplias.
#### Scenario: Abrir creación
- **WHEN** el usuario abre la acción
- **THEN** ve instrucciones de copia y uso con su IA y el control para cargar el ZIP
#### Scenario: Copiar sin visualizar
- **WHEN** pulsa copiar prompt o copiar JSON
- **THEN** el portapapeles recibe el contenido correspondiente sin abrir una vista del JSON

### Requirement: Preparación con IA externa
El prompt SHALL pedir a la IA resolver dudas funcionales sobre el vídeo y los materiales existentes y entregar el ZIP compatible.
#### Scenario: Preparar contenido
- **WHEN** el usuario pasa el prompt a su IA
- **THEN** las instrucciones solicitan aclarar objetivo, público, duración, imágenes y guion y entregar un JSON con imágenes coincidentes dentro del ZIP
#### Scenario: Cargar paquete
- **WHEN** se carga un ZIP válido desde el modal
- **THEN** se crea el proyecto con el importador existente
