# Transiciones

## ADDED Requirements

### Requirement: Disolución entre imágenes
La aplicación SHALL aplicar una transición gradual entre imágenes consecutivas en la vista previa de vídeo y la exportación, conservando los tiempos de la línea de tiempo.

#### Scenario: Imágenes consecutivas
- **WHEN** dos imágenes se encuentran sin hueco
- **THEN** la imagen anterior se desvanece mientras aparece la siguiente

#### Scenario: Hueco temporal
- **WHEN** existe un hueco entre imágenes
- **THEN** se conserva el fondo negro del hueco
