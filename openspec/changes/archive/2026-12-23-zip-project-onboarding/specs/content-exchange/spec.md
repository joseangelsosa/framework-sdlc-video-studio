# Spec Delta

## ADDED Requirements

### Requirement: Paquete de contenido ZIP

La aplicación SHALL importar un ZIP con un contrato JSON versión 1 y las imágenes referenciadas por nombre en la misma carpeta del contrato.

#### Scenario: Paquete de la IA
- **WHEN** se importa un ZIP con un JSON válido y todas sus imágenes
- **THEN** se crean los bloques en orden con sus guiones, imágenes y duraciones iniciales

#### Scenario: Paquete incompleto
- **WHEN** falta el JSON, una imagen o hay varios contratos posibles
- **THEN** se indica el problema y no se crea un proyecto

#### Scenario: Paquete inseguro
- **WHEN** el ZIP contiene rutas inseguras, enlaces, entradas duplicadas o supera los límites admitidos
- **THEN** se rechaza sin extraer archivos fuera del proyecto

### Requirement: Prompt para paquete ZIP

La aplicación SHALL ofrecer un prompt copiable que solicite a la IA entregar un ZIP con el JSON y las imágenes y describa el formato admitido.

#### Scenario: Preparar la IA
- **WHEN** se consulta el prompt
- **THEN** las instrucciones incluyen el nombre del contrato, los nombres de imagen y un ejemplo JSON válido
