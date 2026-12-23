# Spec Delta

## ADDED Requirements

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
