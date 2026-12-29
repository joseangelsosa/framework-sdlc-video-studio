# portable-installation Specification

## Purpose
Preparar y comprobar la instalación local de Video Studio y sus herramientas de vídeo y narración en macOS y Windows.

## Requirements

### Requirement: Instalación local portable
La aplicación SHALL ofrecer un procedimiento para preparar dependencias y voz en macOS y Windows.

#### Scenario: Preparación de voz
- **WHEN** se ejecuta el instalador en un equipo compatible con conexión
- **THEN** se prepara el entorno, se descargan modelo y voces y se comprueba la síntesis local

#### Scenario: Síntesis sin conexión
- **WHEN** se generan narraciones en es, en-US o en-GB después de instalar
- **THEN** el proceso de la aplicación usa las voces incluidas sin conexión; si faltan recursos se puede importar audio y reintentar la instalación

#### Scenario: Dependencia ausente
- **WHEN** falla una dependencia o la descarga
- **THEN** se informa del fallo y se documenta cómo reintentar

#### Scenario: Preparación de herramientas
- **WHEN** se comprueban las herramientas de vídeo
- **THEN** se verifican FFmpeg, FFprobe, libx264 y AAC y se indican los pasos de recuperación en README para macOS y Windows

### Requirement: Uso portable
La aplicación SHALL resolver la voz instalada y ofrecer subtítulos e información del proyecto en ambos sistemas.

#### Scenario: Configuración local
- **WHEN** se inicia con la configuración automática o una ruta explícita
- **THEN** se utiliza el intérprete correspondiente y se conserva la opción personal

#### Scenario: Subtítulos
- **WHEN** se exporta un vídeo con subtítulos
- **THEN** se genera la capa PNG y se integra en la exportación en ambos sistemas

#### Scenario: Información
- **WHEN** se consulta la información de la aplicación
- **THEN** se muestran José Ángel Sosa, un enlace al repositorio y la licencia MIT del código propio

#### Scenario: Actualización
- **WHEN** se instala desde Git o un ZIP y se actualiza la aplicación
- **THEN** README explica el procedimiento y la recuperación sin sobrescribir preferencias personales
