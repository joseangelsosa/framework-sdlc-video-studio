# independent-audio Specification

## Purpose
Mantiene el intervalo visual cuando la voz termina antes.

## Requirements

### Requirement: Audio más corto que el vídeo
La vista previa y la exportación SHALL conservar el intervalo de vídeo aunque la voz termine antes.
#### Scenario: Cortinilla final
- **WHEN** la voz termina antes de la última imagen
- **THEN** el vídeo conserva la imagen hasta el final y la voz queda en silencio
#### Scenario: Recorte sin audio disponible
- **WHEN** el inicio recortado de un clip supera el audio disponible
- **THEN** el tramo se reproduce en silencio y se genera el vídeo

### Requirement: Estado ocupado
La interfaz SHALL informar cuando no puede iniciar una vista previa por una operación en curso.
#### Scenario: Operación en curso
- **WHEN** se solicita la vista previa mientras la aplicación está ocupada
- **THEN** se muestra un aviso y se conserva el proyecto
