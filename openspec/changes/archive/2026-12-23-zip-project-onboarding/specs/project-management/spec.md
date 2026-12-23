# Spec Delta

## ADDED Requirements

### Requirement: Crear proyecto desde la pantalla inicial

La aplicación SHALL ofrecer la carga de un paquete ZIP como acción principal cuando no hay un proyecto abierto y crear una carpeta local nueva para el contenido válido.

#### Scenario: Primera carga
- **WHEN** el usuario sube un ZIP válido sin proyecto abierto
- **THEN** la aplicación guarda un proyecto nuevo, abre sus pistas y muestra cómo generar las narraciones

#### Scenario: Error de carga
- **WHEN** el paquete no es válido
- **THEN** la pantalla inicial informa del problema y permite elegir otro archivo

#### Scenario: Nombre repetido
- **WHEN** ya existe una carpeta con el nombre del proyecto
- **THEN** se utiliza una carpeta nueva sin sobrescribir el proyecto anterior
