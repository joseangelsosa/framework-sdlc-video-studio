# session-metadata-import Specification

## Purpose
Importar metadatos de edición que referencian un vídeo original conservado.

## Requirements

### Requirement: Edición sobre el original conservado
La aplicación SHALL conservar el vídeo original durante la preparación y montar una respuesta de IA sin incluir vídeo en el ZIP.

#### Scenario: Preparar para IA
- **WHEN** se prepara una copia ligera
- **THEN** se ofrece el prompt vinculado a esa grabación y la descarga de la copia sin cerrar el modal

#### Scenario: Montar metadatos
- **WHEN** el ZIP contiene session.json y cortinillas con el identificador de la preparación
- **THEN** los intervalos se aplican al original conservado y el modal permanece abierto

#### Scenario: Preparación incompatible
- **WHEN** falta el original o no coincide el identificador o la duración
- **THEN** se rechaza el montaje sin perder el original
