# subtitle-track-controls Specification

## Purpose
Documentar el comportamiento de Video Studio para subtitle track controls.

## Requirements

### Requirement: Activación de pista
La pista SHALL empezar desactivada y permitir activar la inclusión de subtítulos mediante un icono.

#### Scenario: Activar y desactivar
- **WHEN** la persona pulsa el icono de la pista
- **THEN** la vista previa y la exportación respetan la visibilidad guardada

#### Scenario: Abrir un proyecto anterior
- **WHEN** el proyecto carece de la nueva configuración de estilo
- **THEN** los subtítulos quedan desactivados y se conservan las frases

### Requirement: Estilo de texto
El editor SHALL ofrecer tamaño, color blanco o negro y opacidad del fondo de color opuesto.

#### Scenario: Ajustar presentación
- **WHEN** se cambia el tamaño con los botones, el color o la opacidad
- **THEN** la muestra proporcional refleja el estilo sobre la imagen

#### Scenario: Guardar estilo
- **WHEN** se guarda el estilo del proyecto
- **THEN** la vista previa y la exportación usan el estilo guardado al activar la pista
