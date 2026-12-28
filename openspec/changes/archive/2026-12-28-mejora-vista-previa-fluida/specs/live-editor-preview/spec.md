## ADDED Requirements
### Requirement: Reutilización de recursos del visor
El visor SHALL conservar los recursos válidos al actualizar el montaje de la misma sesión y preparar los próximos tramos sin esperar un vídeo completo.

#### Scenario: Edición sin cambiar recursos
- **WHEN** se modifica una posición o un subtítulo
- **THEN** el visor reutiliza los medios que mantienen su identidad y refleja el plan actualizado

#### Scenario: Cambio de sesión
- **WHEN** se abre otro proyecto o llega una preparación de la sesión anterior
- **THEN** se liberan los medios anteriores y se ignoran los resultados obsoletos
