## MODIFIED Requirements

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
