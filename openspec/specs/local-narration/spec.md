# local-narration Specification

## Purpose
Permite generar narraciones con el entorno local disponible y conservar los datos de cada síntesis.

## Requirements

### Requirement: Síntesis opcional
La aplicación SHALL permitir generar audio de una escena con Kokoro local mediante el entorno configurado, seleccionar idioma, voz y velocidad, y conservar el WAV asociado a la escena.

#### Scenario: Narración española
- **WHEN** se genera un guion con ef_dora a velocidad 0.9
- **THEN** se guarda un WAV válido y se asocia a la escena

#### Scenario: Entorno no disponible
- **WHEN** falta el intérprete o los recursos locales de Kokoro
- **THEN** se informa del fallo sin impedir importar audio existente

### Requirement: Trazabilidad de síntesis
La aplicación SHALL registrar texto o su hash, voz, idioma, velocidad, modelo, versiones, tiempos y avisos, y validar la salida antes de asociarla.

#### Scenario: Audio inválido
- **WHEN** la síntesis produce audio vacío o no válido
- **THEN** se informa del error y se conserva la referencia anterior
