# subtitle-track-controls Specification

## Purpose
Documentar el comportamiento de Video Studio para subtitle track controls.

## Requirements

### Requirement: Activación de pista
La pista SHALL empezar activada y permitir alternar la inclusión de subtítulos mediante un icono. Al abrir proyectos se conservará su preferencia de activación si existe; en ausencia de esta preferencia se utilizará el estado activado.

#### Scenario: Activar y desactivar
- **WHEN** la persona pulsa el icono de la pista
- **THEN** la vista previa y la exportación respetan la visibilidad guardada

#### Scenario: Abrir un proyecto anterior
- **WHEN** el proyecto anterior carece de una preferencia de activación de subtítulos
- **THEN** la pista empieza activada y se conservan las frases

#### Scenario: Respetar preferencia guardada
- **WHEN** se abre un proyecto con una preferencia explícita de subtítulos
- **THEN** se restaura el valor guardado independientemente de los valores por defecto

### Requirement: Estilo de texto
El editor SHALL ofrecer tamaño, color blanco o negro y opacidad del fondo de color opuesto.

#### Scenario: Ajustar presentación
- **WHEN** se cambia el tamaño con los botones, el color o la opacidad
- **THEN** la muestra proporcional refleja el estilo sobre la imagen

#### Scenario: Guardar estilo
- **WHEN** se guarda el estilo del proyecto
- **THEN** la vista previa y la exportación usan el estilo guardado al activar la pista
