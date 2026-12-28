# ai-preparation-package Specification

## Purpose
Preparar un paquete ligero con instrucciones y adjuntos para analizar una sesión con una IA externa.

## Requirements

### Requirement: Paquete de entrada para IA
La aplicación SHALL descargar un ZIP con el prompt completo y los recursos de preparación disponibles.

#### Scenario: Preparar paquete
- **WHEN** la persona descarga el paquete
- **THEN** incluye el vídeo ligero, el prompt, una guía y los adjuntos opcionales, sin el original pesado

### Requirement: Instrucciones transparentes y visuales relevantes
La aplicación SHALL mostrar las instrucciones generales y específicas incluidas en el prompt.

#### Scenario: Marca incierta
- **WHEN** la grabación parece vinculada a una empresa y el logo no está claro
- **THEN** el prompt pide solicitar el logo o buscar una fuente oficial y esperar la validación antes de usarlo

#### Scenario: Selección visual
- **WHEN** se prepara el montaje
- **THEN** el prompt prioriza recursos relevantes y capturas del original, con imágenes nuevas cuando aporten valor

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

### Requirement: Dos versiones de entrada
La aplicación SHALL ofrecer un ZIP contenedor con dos paquetes independientes, uno con el vídeo de análisis y otro sin vídeo. Ambos SHALL incluir el prompt y adjuntos disponibles. La versión sin vídeo SHALL indicar cómo reutilizar la grabación compartida anteriormente.
#### Scenario: Paquete completo
- **WHEN** la persona abre la versión completa
- **THEN** encuentra el vídeo de análisis, el prompt, la guía y los adjuntos
#### Scenario: Reutilizar vídeo
- **WHEN** la persona descarga la versión sin vídeo para otro perfil
- **THEN** recibe el nuevo prompt y adjuntos con la misma identidad y una guía para reutilizar el vídeo previo
