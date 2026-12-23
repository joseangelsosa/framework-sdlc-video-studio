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

### Requirement: Voz predeterminada según guion
La aplicación SHALL elegir una voz española o inglesa según el idioma detectado del guion y permitir al usuario cambiar idioma y voz para cada bloque.

#### Scenario: Guion inglés
- **WHEN** un bloque contiene un guion en inglés sin elección manual
- **THEN** se propone una voz inglesa

#### Scenario: Elección manual
- **WHEN** el usuario cambia la voz de un bloque y reabre el proyecto
- **THEN** se conserva su elección

### Requirement: Estado y generación por bloque
La aplicación SHALL mostrar el estado de cada narración, generar automáticamente las pendientes al crear el montaje desde el paquete de contenido con la voz elegida y permitir editar y regenerar desde el modal del bloque. Al abrir un archivo de proyecto recuperará las narraciones y los pendientes conservando sus estados.

#### Scenario: Bloque pendiente
- **WHEN** se crea el montaje desde un ZIP de contenido con bloques sin audio
- **THEN** se generan las narraciones pendientes y se muestra su estado

#### Scenario: Reabrir bloque pendiente
- **WHEN** se abre un ZIP de proyecto que contiene un bloque pendiente y otro con voz guardada
- **THEN** se conservan ambos estados hasta solicitar una narración

#### Scenario: Generación de pendientes
- **WHEN** se solicita generar narraciones pendientes
- **THEN** se generan las que faltan o están desactualizadas sin sustituir las listas

#### Scenario: Guion modificado
- **WHEN** cambia el guion después de generar audio
- **THEN** se indica que la narración está desactualizada y se puede regenerar con la misma voz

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
