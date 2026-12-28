# prompt-hub Specification

## Purpose
Organizar y transferir perfiles de instrucciones para generar proyectos con IA.

## Requirements

### Requirement: Centro de prompts
La aplicación SHALL ofrecer una entrada de creación con perfiles editables para imágenes y sesiones.

#### Scenario: Seleccionar perfil
- **WHEN** se elige un perfil
- **THEN** se prepara el flujo de imágenes o sesión con las instrucciones correspondientes

#### Scenario: Gestionar perfiles
- **WHEN** se edita, restaura, duplica, importa o exporta un perfil
- **THEN** se conservan los perfiles locales y se protege el contrato de intercambio

### Requirement: Montaje visual mixto
La aplicación SHALL montar clips del original, capturas extraídas localmente e imágenes del ZIP según el contrato de sesión.

#### Scenario: Montaje mixto
- **WHEN** el JSON combina vídeo, captura e imagen
- **THEN** se crean los recursos y clips en orden con una sola fuente de voz por intervalo

#### Scenario: Recurso inválido
- **WHEN** falta una imagen o la captura está fuera del original
- **THEN** se rechaza el montaje sin perder el original
