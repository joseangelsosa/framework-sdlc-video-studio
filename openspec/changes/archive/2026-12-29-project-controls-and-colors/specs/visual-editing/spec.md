## MODIFIED Requirements
### Requirement: Colores de entrada y salida
El proyecto SHALL permitir elegir colores RGB independientes para inicio y fin. Los colores black y white anteriores siguen siendo válidos. Los proyectos sin colores guardados usan negro. Las preferencias inicializan proyectos nuevos y no cambian proyectos existentes.

#### Scenario: Guardar colores
- **WHEN** se cambia un color y se reabre el proyecto
- **THEN** se recupera la selección independiente

#### Scenario: Proyecto anterior
- **WHEN** se abre un proyecto sin colores guardados
- **THEN** ambos colores son negros

#### Scenario: Color inválido
- **WHEN** se recibe un valor que no es black, white o un color RGB válido
- **THEN** se rechaza el valor
