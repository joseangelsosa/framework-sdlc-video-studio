# pronunciation-dictionary Specification

## Purpose
Permitir ajustar la pronunciación de la voz por proyecto conservando el guion y los subtítulos originales.

## Requirements

### Requirement: Sustituciones de voz
El proyecto SHALL aplicar sustituciones literales por términos completos antes de generar la voz y conservar el guion de los subtítulos.

#### Scenario: Generar con excepciones
- **WHEN** el guion contiene un término configurado
- **THEN** la síntesis recibe su lectura configurada y el subtítulo conserva el original

#### Scenario: Coincidencias y límites
- **WHEN** hay diferencias de mayúsculas, términos solapados o palabras más largas
- **THEN** solo se sustituyen coincidencias completas exactas, primero las más largas y sin sustitución recursiva

### Requirement: Edición y estado
La interfaz SHALL permitir editar y escuchar las entradas y señalar la voz generada que requiere regeneración.

#### Scenario: Cambiar una entrada
- **WHEN** cambia la lectura de un término
- **THEN** los bloques cuya voz generada cambia quedan desactualizados y los audios importados se conservan

#### Scenario: Escuchar y guardar
- **WHEN** se prueba una lectura o se guarda el diccionario
- **THEN** la prueba usa la voz del proyecto y las entradas inválidas no se guardan
