# Spec Delta

## ADDED Requirements

### Requirement: Narración por bloque

La aplicación SHALL permitir generar narraciones para uno o varios bloques y conservar un archivo de audio independiente por bloque con sus metadatos.

#### Scenario: Generación múltiple
- **WHEN** se solicita generar voz para dos bloques con guion
- **THEN** cada bloque recibe su propio WAV y su duración inicial procede del audio generado

#### Scenario: Fallo parcial
- **WHEN** falla la síntesis de un bloque
- **THEN** se informa del bloque y se conserva su audio anterior y los resultados válidos de otros bloques

### Requirement: Guion desactualizado

La aplicación SHALL identificar las narraciones cuyo guion cambió desde la síntesis.

#### Scenario: Guion editado
- **WHEN** se modifica el texto de un bloque con narración generada
- **THEN** se indica que el audio está desactualizado y se solicita regenerarlo o sustituirlo antes de exportar
