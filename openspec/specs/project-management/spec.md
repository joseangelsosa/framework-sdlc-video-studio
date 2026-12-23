# project-management Specification

## Purpose
Permite organizar escenas y conservar sus entradas para reabrir proyectos y validar el montaje.

## Requirements

### Requirement: Persistencia de escenas
La aplicación SHALL crear, guardar y reabrir proyectos con título, escenas ordenadas, guion y referencias a imagen y audio.

#### Scenario: Reapertura
- **WHEN** se guarda y reabre un proyecto con dos escenas
- **THEN** se recuperan título, orden, textos y referencias

### Requirement: Validación previa
La aplicación SHALL impedir la exportación si faltan entradas o sus formatos son incompatibles e identificar la escena y el problema.

#### Scenario: Escena incompleta
- **WHEN** una escena carece de imagen o narración
- **THEN** la exportación queda bloqueada y se indica qué falta

#### Scenario: Archivo inválido
- **WHEN** una referencia no existe o su contenido no es compatible
- **THEN** se informa del archivo y la escena afectados

### Requirement: Persistencia temporal

La aplicación SHALL guardar posiciones y duraciones de imagen y audio con referencias al bloque y recuperar esos tiempos al abrir el proyecto.

#### Scenario: Reapertura de edición
- **WHEN** se guardan tiempos ajustados y se reabre el proyecto
- **THEN** las pistas y los guiones conservan sus asociaciones y posiciones

### Requirement: Proyectos anteriores

La aplicación SHALL abrir proyectos de escenas anteriores y convertir su orden y duración de audio en una línea de tiempo inicial sin perder referencias.

#### Scenario: Proyecto de escenas
- **WHEN** se abre un proyecto anterior con dos escenas completas
- **THEN** se organiza cada imagen y audio consecutivamente según la duración de su narración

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
