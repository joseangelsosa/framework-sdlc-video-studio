# editor-architecture Specification

## Purpose
Separar el estado de sesión y sus cálculos de la interfaz del editor.

## Requirements

### Requirement: Estado de sesión desacoplado de la interfaz
El editor SHALL mantener una representación del estado inicial y calcular las huellas de vista previa y de cambios pendientes mediante lógica utilizable sin iniciar NiceGUI. La separación SHALL conservar el comportamiento visible y el formato de los proyectos.

#### Scenario: Sesión inicial
- **WHEN** se crea una sesión de editor
- **THEN** comienza sin proyecto ni vista previa, con la escala y resolución actuales predeterminadas

#### Scenario: Vista previa y cursor
- **WHEN** solo cambia la marca de reproducción de un proyecto
- **THEN** la huella de contenido de la vista previa no cambia

#### Scenario: Cambios del editor
- **WHEN** cambia el estado de proyecto o selección guardada desde el último guardado
- **THEN** se detectan cambios pendientes y al restaurar el estado guardado dejan de detectarse

#### Scenario: Sin proyecto
- **WHEN** la sesión no tiene proyecto
- **THEN** no se marca como modificada
