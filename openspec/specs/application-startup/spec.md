# application-startup Specification

## Purpose
Permite iniciar la interfaz local de Video Studio mediante el comando documentado.

## Requirements

### Requirement: Inicio local
La aplicación SHALL servir la interfaz al ejecutar el comando de inicio documentado.

#### Scenario: Primera petición
- **WHEN** se ejecuta `python -m video_studio.ui` con NiceGUI disponible y se abre la dirección local
- **THEN** se muestra Video Studio sin errores de importación

#### Scenario: Reejecución del punto de entrada
- **WHEN** el servidor reejecuta el archivo del punto de entrada
- **THEN** las importaciones del proyecto se resuelven correctamente
