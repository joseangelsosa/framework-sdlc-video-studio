# sequential-session-preparation Specification

## Purpose
Guiar la preparación de una sesión mediante pasos progresivos y conservar el nombre de la copia ligera.

## Requirements

### Requirement: Pasos de preparación progresivos
La aplicación SHALL mostrar cada paso tras completar el anterior.

#### Scenario: Preparar sesión
- **WHEN** termina la compresión, se confirma el perfil y se prepara el contenido para la IA
- **THEN** se muestran sucesivamente los pasos de selección, preparación para IA y carga del ZIP

#### Scenario: Cambiar perfil
- **WHEN** se cambia el perfil confirmado
- **THEN** se solicita confirmarlo de nuevo antes de mostrar la carga de respuesta

### Requirement: Nombre de la copia ligera
La aplicación SHALL añadir VideoStudio-Light al nombre base del original y descargar la copia como MP4.

#### Scenario: Descargar copia
- **WHEN** se descarga una copia preparada a partir de una grabación
- **THEN** el nombre conserva el nombre base de la grabación y lleva el prefijo indicado

### Requirement: Preparación de sesiones reutilizable
La aplicación SHALL conservar la identidad de la grabación al cambiar el perfil y permitir preparar nuevas instrucciones sobre ella.
#### Scenario: Cambiar de perfil
- **WHEN** la persona elige otro perfil después de compartir el vídeo
- **THEN** el nuevo prompt conserva el identificador y los tiempos de la misma grabación
