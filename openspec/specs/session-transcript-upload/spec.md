# session-transcript-upload Specification

## Purpose
Incorporar transcripciones opcionales al prompt de análisis de una sesión.

## Requirements

### Requirement: Transcripción opcional de sesión
La aplicación SHALL aceptar archivos VTT, DOC y DOCX y añadir su contenido al prompt de sesión.

#### Scenario: Archivo válido
- **WHEN** la persona carga una transcripción compatible
- **THEN** el prompt incluye su texto y conserva los tiempos del VTT

#### Scenario: Archivo incompatible
- **WHEN** el archivo no se puede leer o supera el límite
- **THEN** la app muestra el motivo y permite continuar sin transcripción

#### Scenario: Cambio de transcripción
- **WHEN** se cambia o elimina la transcripción después de preparar el prompt
- **THEN** se solicita preparar de nuevo el contenido antes de cargar una respuesta
