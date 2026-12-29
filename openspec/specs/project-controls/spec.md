# project-controls Specification

## Purpose
Definir los valores de proyecto, las voces por idioma, los colores de fundido y las acciones del proyecto abierto.

## Requirements

### Requirement: Valores de proyectos nuevos
La aplicación SHALL organizar los valores de proyectos nuevos en categorías y permitir voces por idioma.
#### Scenario: Navegar valores
- **WHEN** se cambia de categoría dentro de Proyectos nuevos
- **THEN** se muestran sus controles y se conserva el borrador de las demás categorías
#### Scenario: Voz automática
- **WHEN** se elige detección automática y se guardan voces para español e inglés
- **THEN** cada guion usa la voz y velocidad del idioma detectado
#### Scenario: Variante y prioridades
- **WHEN** se detecta inglés o un bloque tiene una voz explícita
- **THEN** se usa la variante inglesa elegida o la voz explícita del bloque, respectivamente
#### Scenario: Contrato de sesión
- **WHEN** se crea un proyecto desde una sesión con idioma de salida
- **THEN** se conserva el idioma solicitado por el contrato
#### Scenario: Voz fija anterior
- **WHEN** se abre una configuración o proyecto con una voz fija anterior
- **THEN** se conserva su idioma, voz y velocidad

### Requirement: Colores de fundido
La aplicación SHALL permitir elegir colores RGB para el inicio y fin del vídeo.
#### Scenario: Elegir colores
- **WHEN** se guardan colores en preferencias o en el proyecto abierto
- **THEN** se conservan al reabrir y se aplican en la exportación
#### Scenario: Colores anteriores e inválidos
- **WHEN** se leen colores black o white anteriores o se recibe un color inválido
- **THEN** los colores anteriores funcionan y el valor inválido se rechaza

### Requirement: Acciones visuales
La aplicación SHALL distinguir las acciones principales de creación de las acciones del proyecto abierto.
#### Scenario: Crear proyecto
- **WHEN** se muestra Nuevo proyecto
- **THEN** sus acciones tienen botones cuadrados compactos con icono y texto
#### Scenario: Proyecto abierto
- **WHEN** hay un proyecto abierto
- **THEN** se muestran tarjetas cuadradas para guardar, voz, pronunciación, fundidos, subtítulos, música y un diálogo de volúmenes de voz, música y audio de vídeo
#### Scenario: Sin proyecto
- **WHEN** no hay proyecto abierto
- **THEN** las acciones del proyecto están visibles y desactivadas
#### Scenario: Abrir y guardar
- **WHEN** se usan Abrir o Guardar desde las tarjetas
- **THEN** se mantienen los controles de cambios pendientes y el flujo de archivo existente
