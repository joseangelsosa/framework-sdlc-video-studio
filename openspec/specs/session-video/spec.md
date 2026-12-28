# session-video Specification

## Purpose
Crear proyectos editables a partir de sesiones de vídeo y sus instrucciones.

## Requirements

### Requirement: Creación desde sesión
La aplicación SHALL ofrecer un prompt copiable y una carga ZIP específica para sesiones, conservando el flujo de imágenes.

#### Scenario: Preparar sesión
- **WHEN** se copia el prompt
- **THEN** solicita detectar idioma, preguntar idioma de salida, revisar vídeo y transcripción opcional y entregar JSON, vídeo y cortinillas.

#### Scenario: Montaje mixto
- **WHEN** se importa un paquete válido con audio original y guiones
- **THEN** se crean clips visuales con intervalos de origen y solo una fuente de voz por intervalo.

#### Scenario: Traducción
- **WHEN** los idiomas difieren
- **THEN** el bloque usa guion traducido y silencia el audio original.

#### Scenario: Voz generada
- **WHEN** se genera la narración de un bloque de sesión
- **THEN** se ajusta al intervalo reservado sin desplazar el montaje o se informa de un error.

#### Scenario: Paquete inválido
- **WHEN** faltan recursos, hay rutas inseguras, tiempos inválidos o audio original en otro idioma
- **THEN** se rechaza el paquete sin crear un proyecto parcial.
