# Narración local

## ADDED Requirements

### Requirement: Voz predeterminada según guion
La aplicación SHALL elegir una voz española o inglesa según el idioma detectado del guion y permitir al usuario cambiar idioma y voz para cada bloque.

#### Scenario: Guion inglés
- **WHEN** un bloque contiene un guion en inglés sin elección manual
- **THEN** se propone una voz inglesa

#### Scenario: Elección manual
- **WHEN** el usuario cambia la voz de un bloque y reabre el proyecto
- **THEN** se conserva su elección

### Requirement: Estado y generación por bloque
La aplicación SHALL mostrar si la narración está pendiente, generándose, lista o desactualizada. Pulsar un bloque sin audio SHALL iniciar su generación. La regeneración de audio existente SHALL requerir una acción explícita.

#### Scenario: Bloque pendiente
- **WHEN** se pulsa un bloque sin audio
- **THEN** se inicia su narración y se muestra el resultado o el error

#### Scenario: Generación de pendientes
- **WHEN** se solicita generar narraciones pendientes
- **THEN** se generan las que faltan o están desactualizadas sin sustituir las listas

#### Scenario: Guion modificado
- **WHEN** cambia el guion después de generar audio
- **THEN** se indica que la narración está desactualizada
