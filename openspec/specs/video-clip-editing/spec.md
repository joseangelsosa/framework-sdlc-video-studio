# video-clip-editing Specification

## Purpose
Definir la importación y edición de vídeos y su audio en el montaje.

## Requirements

### Requirement: Importación e inserción de vídeo
La aplicación SHALL permitir crear un proyecto vacío desde Editar vídeo y arrastrar un archivo de vídeo por operación a la línea de tiempo de un proyecto nuevo o existente. Validará el archivo, admitirá los formatos legibles por FFmpeg y comunicará errores sin alterar el montaje.

#### Scenario: Inserción sobre un visual
- **WHEN** se suelta un vídeo sobre un clip visual
- **THEN** se inserta antes del clip completo, al inicio o pegado al final del visual anterior, y se desplaza el contenido necesario

#### Scenario: Inserción en hueco o pista vacía
- **WHEN** se suelta un vídeo en un hueco o en una pista visual vacía
- **THEN** comienza al terminar el visual anterior o en cero si no existe

#### Scenario: Desplazamiento encadenado
- **WHEN** la inserción desplaza un visual con clips enlazados y estos encuentran clips que estorban
- **THEN** se desplazan los enlazados y los obstáculos con sus enlaces conservando orden y sincronización

#### Scenario: Conflicto irresoluble
- **WHEN** la propagación de una inserción no puede respetar las restricciones y enlaces
- **THEN** se cancela toda la inserción, se informa y el montaje permanece intacto

#### Scenario: Inserción que cabe en un hueco
- **WHEN** el vídeo insertado cabe por completo antes del siguiente visual
- **THEN** los clips posteriores no se desplazan y se conserva el resto del hueco

### Requirement: Pistas y audio de vídeo
La aplicación SHALL colocar imágenes y vídeos en una única pista visual sin solapamientos y audio de vídeo en una pista compartida distinta de voz y música. Usará la primera pista de vídeo y la primera de audio disponibles; si falta audio creará silencio enlazado. Permitirá controles de activación y volumen por pista y clip, ondas disponibles y volumen inicial del 100 %.

#### Scenario: Vídeo sin audio
- **WHEN** se importa un vídeo sin pista de audio
- **THEN** se crea un clip de silencio enlazado al vídeo

#### Scenario: Mezcla
- **WHEN** el audio de vídeo está activo junto a voz y música
- **THEN** se mezclan aplicando los controles de volumen y activación

#### Scenario: Controles de volumen y activación
- **WHEN** un clip de audio de vídeo y su pista están activos
- **THEN** se multiplican los niveles de ambos; si cualquiera se desactiva el clip no suena

### Requirement: Edición de vídeo
Los clips de vídeo y su audio SHALL admitir movimiento, recorte, selección múltiple, ajuste magnético, deshacer y rehacer y guardado, respetando enlaces y restricciones existentes.

#### Scenario: Edición y recuperación
- **WHEN** se recorta y mueve un vídeo enlazado y se deshace la acción
- **THEN** se recuperan las posiciones y enlaces anteriores
