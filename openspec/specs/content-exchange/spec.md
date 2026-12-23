# content-exchange Specification

## Purpose
Facilita preparar materiales externos mediante prompts y contratos asociados a las escenas del proyecto.

## Requirements

### Requirement: Materiales de intercambio
La aplicación SHALL permitir consultar y exportar prompts y contratos de imagen y guion con los campos necesarios para asociarlos a escenas.

#### Scenario: Exportación de contrato
- **WHEN** se exportan los materiales de un proyecto
- **THEN** incluyen identificadores de escena, texto de guion y requisitos de imagen para herramientas externas

### Requirement: Prompt reutilizable

La aplicación SHALL mostrar y permitir copiar o exportar un prompt para una IA externa con instrucciones de guion, imágenes y el contrato JSON esperado.

#### Scenario: Preparar contenido
- **WHEN** se abre la opción de contrato y prompt
- **THEN** se muestran instrucciones y un ejemplo válido con identificadores de bloque y nombres de imágenes

### Requirement: Importación de bloques

La aplicación SHALL importar un contrato JSON versionado con bloques ordenados, identificadores, guion y referencias de imagen, y crear su organización inicial en la línea de tiempo.

#### Scenario: Contrato válido
- **WHEN** se importa un contrato con dos bloques e imágenes disponibles
- **THEN** se crean dos bloques en orden con sus textos e imágenes asociados

#### Scenario: Contrato inválido
- **WHEN** faltan campos requeridos o se repiten identificadores
- **THEN** se informa del problema sin reemplazar el proyecto actual

#### Scenario: Imagen pendiente
- **WHEN** una imagen referenciada aún no está disponible
- **THEN** el bloque se conserva como pendiente y se impide renderizar hasta resolverla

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
