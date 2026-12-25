# project-management Specification

## Purpose
Permite organizar escenas y conservar sus entradas para reabrir proyectos y validar el montaje.

## Requirements

### Requirement: Persistencia de escenas
La aplicación SHALL guardar el montaje como un único archivo ZIP autocontenido con JSON de proyecto versionado, todos los campos del montaje y todos los archivos de imagen, voz y música referenciados. SHALL proponer el título del vídeo como nombre del archivo en `~/Documents/Video Studio/`, crear la carpeta de destino si es la predeterminada y aún no existe, y permitir seleccionar otro destino.

#### Scenario: Reapertura
- **WHEN** se guarda un montaje con escenas, ajustes y recursos, se elimina la copia temporal y se abre el ZIP
- **THEN** se recupera íntegramente el estado y los recursos referenciados sin depender de la carpeta anterior

#### Scenario: Primer guardado
- **WHEN** se guarda por primera vez un proyecto y la carpeta predeterminada no existe
- **THEN** se crea `~/Documents/Video Studio/` y se guarda un único ZIP con el título del vídeo

#### Scenario: Guardado fallido
- **WHEN** un recurso referenciado falta o se produce un error de escritura
- **THEN** se informa del problema y se conserva el montaje y cualquier ZIP previo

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
La aplicación SHALL permitir abrir el JSON de un proyecto anterior y recuperar sus recursos en una raíz temporal; si procede, convertirá las escenas a la línea de tiempo inicial sin modificar su origen.

#### Scenario: Proyecto de escenas
- **WHEN** se abre un proyecto anterior con dos escenas completas
- **THEN** se organiza cada imagen y audio consecutivamente según la duración de su narración, conservando el original

### Requirement: Crear proyecto desde la pantalla inicial
La aplicación SHALL ofrecer la creación guiada desde un ZIP de contenido y preparar una raíz temporal nueva para su contenido válido.

#### Scenario: Primera carga
- **WHEN** el usuario sube un ZIP de contenido válido sin montaje abierto
- **THEN** la aplicación prepara sus pistas y muestra cómo generar las narraciones

#### Scenario: Error de carga
- **WHEN** el paquete no es válido
- **THEN** la pantalla informa del problema y permite elegir otro archivo sin perder un montaje activo

#### Scenario: Nombre repetido
- **WHEN** se carga otro paquete con el mismo título
- **THEN** se utiliza una raíz temporal nueva sin sobrescribir los proyectos guardados

### Requirement: Apertura y ciclo temporal
La aplicación SHALL validar el ZIP de proyecto y todas sus referencias antes de sustituir el montaje. SHALL conservar una copia automática de trabajo durante la sesión y limpiar únicamente sus recursos temporales al cambiar o cerrar la sesión, conservando los archivos guardados, los originales y las exportaciones.

#### Scenario: ZIP inválido
- **WHEN** un ZIP contiene archivos ausentes, rutas inseguras, enlaces o JSON inválido
- **THEN** se rechaza sin extraer fuera de la raíz ni sustituir el montaje activo

#### Scenario: Finalizar montaje
- **WHEN** el usuario cambia de proyecto o la sesión termina
- **THEN** se elimina la raíz temporal correspondiente y permanecen los ZIP guardados y las exportaciones

### Requirement: Persistencia de vídeos editados
La aplicación SHALL guardar en el ZIP una sola copia de cada vídeo importado y el estado necesario para reconstruir sus fragmentos, intervalos fuente, posiciones, enlaces, controles de audio y disoluciones. SHALL abrir proyectos anteriores conservando su contenido y comportamiento existente.

#### Scenario: Guardar y reabrir
- **WHEN** se guarda y reabre un proyecto con vídeo dividido y una disolución desactivada
- **THEN** se recuperan los fragmentos y ajustes y se reutiliza el recurso original guardado

#### Scenario: Proyecto anterior
- **WHEN** se abre un proyecto creado antes de esta funcionalidad
- **THEN** se conservan sus imágenes, audios, tiempos y ajustes existentes
