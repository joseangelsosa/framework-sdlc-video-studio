## ADDED Requirements

### Requirement: Regenerar al cambiar voz general
La aplicación SHALL regenerar los bloques narrables de Kokoro y pendientes con un clip de voz presente en el montaje al confirmar un cambio real de voz general, utilizando la configuración efectiva de cada bloque, conservando los audios ajenos a Kokoro y los tiempos manuales del montaje. Los tiempos automáticos se reajustarán según las reglas existentes. Las voces generadas desactualizadas se detectarán antes de exportar.

#### Scenario: Cambio de voz general
- **WHEN** se cambia la voz general de un proyecto con bloques generados y pendientes
- **THEN** se inicia automáticamente la síntesis de todos los bloques narrables vivos de Kokoro con la voz efectiva y se conservan las preferencias específicas, los recursos anteriores hasta obtener uno válido y los audios ajenos a Kokoro

#### Scenario: Selección idéntica
- **WHEN** se confirma una configuración general igual a la guardada
- **THEN** no se inicia una nueva generación

#### Scenario: Fallo parcial y reintento
- **WHEN** falla una síntesis durante el cambio de voz, incluidos cambios al modo automático
- **THEN** se conservan el audio y subtítulos anteriores del bloque, se advierte y se puede reintentar el bloque desactualizado sin perder los resultados válidos

#### Scenario: Bloques o voces eliminados
- **WHEN** se borra un bloque o su clip de voz y se cambia la voz general o se reintentan pendientes
- **THEN** no se sintetiza ni se restaura su narración; deshacer el borrado vuelve a hacer elegible el clip restaurado

#### Scenario: Clip eliminado durante la síntesis
- **WHEN** el clip de voz deja de existir antes de aplicar el resultado
- **THEN** el resultado no modifica ni recrea el bloque o clip eliminado
