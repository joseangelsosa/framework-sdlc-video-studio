# Intercambio de contenido

## ADDED Requirements

### Requirement: Prompt de cortinillas
El prompt SHALL pedir una imagen de apertura y otra de cierre sin voz, de dos segundos cada una, junto con los bloques narrados.

#### Scenario: Preparar contenido
- **WHEN** se consulta el prompt y su ejemplo
- **THEN** el contrato versión 2 incluye apertura, contenido y cierre en ese orden con imágenes identificadas

### Requirement: Proyecto inicial
El editor SHALL crear proyectos nuevos con cortinillas visuales de dos segundos al inicio y al final y un bloque central editable.

#### Scenario: Crear proyecto
- **WHEN** se crea un proyecto manual
- **THEN** las cortinillas tienen solo imagen y el bloque central dispone de imagen y voz

### Requirement: Intercambio de roles
El importador y exportador SHALL conservar roles y duraciones y rechazar roles inválidos.

#### Scenario: Importar paquete
- **WHEN** se importa el ZIP del ejemplo
- **THEN** se copian las imágenes y se crean pistas de voz solo para contenido

#### Scenario: Rechazar roles inválidos
- **WHEN** el contrato declara un rol desconocido o una cortinilla con voz
- **THEN** la importación falla antes de crear el proyecto

#### Scenario: Exportar secuencia editada
- **WHEN** se exporta una secuencia editada
- **THEN** el contrato conserva los roles existentes y la duración de cada bloque
