## ADDED Requirements
### Requirement: Escala y regla adaptables
El editor web SHALL permitir reducir la escala hasta un píxel por segundo y espaciar las etiquetas según el zoom sin sufijo de unidad.
#### Scenario: Zoom reducido
- **WHEN** la persona reduce el zoom al mínimo
- **THEN** se muestran más segundos sin modificar los tiempos del montaje
#### Scenario: Etiquetas legibles
- **WHEN** cambia la escala
- **THEN** la regla muestra segundos en intervalos separados sin sufijo
#### Scenario: Escala guardada
- **WHEN** se guarda y reabre un proyecto
- **THEN** se recupera la escala de vista
