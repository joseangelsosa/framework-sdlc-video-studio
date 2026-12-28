# direct-media-creation Specification

## Purpose
Ofrecer entradas separadas para crear desde imágenes y editar grabaciones con ayuda de IA.

## Requirements

### Requirement: Entradas separadas
La aplicación SHALL ofrecer acceso independiente a imágenes y guion y a la edición de vídeo con IA.

#### Scenario: Nuevo proyecto
- **WHEN** la persona abre Nuevo proyecto
- **THEN** puede elegir la creación desde imágenes y guion o la edición de vídeo con prompt de IA

### Requirement: Prioridad visual
La edición con IA SHALL permitir elegir entre priorizar el vídeo y priorizar imágenes generadas.

#### Scenario: Prioridad inicial
- **WHEN** se prepara el prompt sin cambiar la selección
- **THEN** se priorizan capturas y clips del original y se solicita autorización para generar imágenes si falta material

#### Scenario: Imágenes generadas
- **WHEN** la persona elige priorizar imágenes generadas
- **THEN** el prompt recomienda generarlas para ilustraciones pertinentes y conserva evidencia visual del original cuando es necesaria

### Requirement: Apertura al importar sesión
La aplicación SHALL abrir el montaje al validar e importar correctamente el ZIP de sesión.

#### Scenario: ZIP válido
- **WHEN** termina correctamente la importación
- **THEN** se cierra el modal y se muestra el montaje

#### Scenario: ZIP inválido
- **WHEN** falla la importación
- **THEN** se mantiene el modal y se muestra el error
