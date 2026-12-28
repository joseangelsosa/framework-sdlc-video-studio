## ADDED Requirements
### Requirement: Visuales informativos en reuniones
Los prompts SHALL priorizar capturas informativas de la grabación y solicitar esquemas nuevos basados en el contenido cuando no exista una representación útil en la reunión. SHALL evitar imágenes de participantes salvo petición expresa o valor informativo directo.

#### Scenario: Pantalla compartida
- **WHEN** la grabación contiene una diapositiva o documento relevante
- **THEN** el prompt prioriza su captura con tiempo de origen

#### Scenario: Información verbal de reunión
- **WHEN** un resumen requiere explicar información sin apoyo visual útil
- **THEN** el prompt solicita un esquema fiel y legible basado en lo hablado

#### Scenario: Demostración con movimiento
- **WHEN** una acción visual aporta información mediante movimiento
- **THEN** el prompt permite usar un clip de la grabación
