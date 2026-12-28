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
