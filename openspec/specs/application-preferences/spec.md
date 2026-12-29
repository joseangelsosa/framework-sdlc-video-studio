# application-preferences Specification

## Purpose
Conservar las preferencias personales de Video Studio y ofrecer su edición segura entre actualizaciones.

## Requirements

### Requirement: Preferencias por usuario
La aplicación SHALL persistir preferencias por usuario y ofrecer una pantalla de configuración.
#### Scenario: Primera apertura
- **WHEN** no existe configuración local
- **THEN** se inicializan los archivos desde los incluidos con tema oscuro e idioma ES
#### Scenario: Actualización
- **WHEN** la aplicación incluye nuevos valores y ya existe un archivo local
- **THEN** se conserva el archivo existente y se inicializan solo los ausentes
#### Scenario: Cambiar valores
- **WHEN** el usuario guarda preferencias de aplicación
- **THEN** se recuperan al volver a abrir y se aplican como valores iniciales a proyectos nuevos

#### Scenario: Cambiar idioma durante la edición
- **WHEN** se cambia el idioma con un proyecto o preparación abiertos
- **THEN** se traducen los controles sin perder el estado ni modificar contenido del usuario
#### Scenario: Archivo inválido
- **WHEN** un archivo local no se puede interpretar
- **THEN** se informa del problema y se conserva el archivo para su reparación
#### Scenario: Perfiles anteriores
- **WHEN** existe un catálogo antiguo de perfiles y no existe el nuevo
- **THEN** se conserva el catálogo antiguo como origen de los perfiles locales; un destino existente tiene prioridad
#### Scenario: Controles de cabecera
- **WHEN** se muestra la cabecera
- **THEN** tema, idioma y configuración están disponibles juntos a la derecha

#### Scenario: Valores iniciales
- **WHEN** se crea un proyecto
- **THEN** se usan los valores configurados de escala, resolución, voz, volúmenes, pistas, subtítulos y fundidos; las preferencias de preparación incluyen perfiles y prioridad visual
- **AND** los datos del archivo y el idioma solicitado por un contrato conservan su valor

### Requirement: Idiomas de interfaz
La aplicación SHALL ofrecer controles de tema e idioma en la cabecera y etiquetas desde archivos ES y EN.
#### Scenario: Cambiar idioma
- **WHEN** se selecciona EN o ES
- **THEN** las etiquetas de la interfaz y la ayuda se muestran en el idioma elegido y se guarda la elección

#### Scenario: Etiquetas accesibles
- **WHEN** se cambia el idioma
- **THEN** botones, pistas, historial, ayudas, nombres accesibles y mensajes del visor usan el idioma elegido

### Requirement: Prompts editables
La aplicación SHALL permitir modificar prompts de usuario y conservarlos al actualizar.
#### Scenario: Editar prompt
- **WHEN** se guarda una instrucción editada
- **THEN** la preparación usa esa instrucción y conserva los datos del contrato
#### Scenario: Restaurar prompt
- **WHEN** se restaura un prompt incluido
- **THEN** se recupera su valor distribuido para ese prompt
