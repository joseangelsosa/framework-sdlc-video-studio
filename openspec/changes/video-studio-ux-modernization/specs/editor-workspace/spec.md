## MODIFIED Requirements
### Requirement: Marco de edición
El editor SHALL distribuir recursos, visor, inspector y línea temporal en un espacio adaptable con paneles ajustables y temas claro y oscuro. El medio del visor SHALL conservar la relación 16:9.

#### Scenario: Ajustar espacio
- **WHEN** la persona cambia el tamaño de ventana o arrastra un separador
- **THEN** los paneles se adaptan y los controles permanecen accesibles

#### Scenario: Inspeccionar selección
- **WHEN** se selecciona un elemento compatible
- **THEN** el inspector muestra sus propiedades admitidas y permite editarlas mediante las operaciones existentes

#### Scenario: Reproducir
- **WHEN** se reproduce o pausa el montaje
- **THEN** el tiempo actual, la duración total y el cursor reflejan el mismo reloj y el medio conserva 16:9

#### Scenario: Cambiar tamaño
- **WHEN** cambia el tamaño de la ventana
- **THEN** el marco conserva 16:9 y permite desplazarse si no cabe

#### Scenario: Acciones de salida
- **WHEN** se abre un proyecto en el editor
- **THEN** Exportar se muestra junto al transporte del visor

### Requirement: Tres bloques superiores
El editor SHALL ofrecer creación y apertura desde la cabecera, recursos e inspector laterales, visor central y montaje inferior. El historial estará disponible desde el espacio de trabajo.

#### Scenario: Sin proyecto
- **WHEN** se inicia el editor sin un proyecto cargado
- **THEN** se puede crear o abrir un proyecto y los controles de montaje permanecen inactivos

#### Scenario: Cargar ZIP
- **WHEN** se carga correctamente un ZIP
- **THEN** se muestran título, ajustes, recursos y vista previa del proyecto

#### Scenario: Carga fallida
- **WHEN** el ZIP no se puede importar
- **THEN** se informa del error y se conserva el proyecto anterior

#### Scenario: Edición de vídeo
- **WHEN** se pulsa Editar vídeo
- **THEN** se crea un proyecto vacío con montaje habilitado

## ADDED Requirements
### Requirement: Cobertura del prototipo
El prototipo SHALL exponer las acciones actuales de la pantalla principal, las pistas y los controles de los modales de configuración con datos de ejemplo y estados comprensibles.

#### Scenario: Revisar pistas
- **WHEN** la persona inspecciona las pistas visual, audio de vídeo, voz, subtítulos y música
- **THEN** encuentra sus acciones de importación, activación, volumen y edición según corresponda

#### Scenario: Revisar configuración
- **WHEN** abre los ajustes de aplicación o proyecto
- **THEN** puede recorrer las secciones y sus campos, guardar o cancelar cambios locales de ejemplo

#### Scenario: Revisar operaciones principales
- **WHEN** consulta creación, apertura, guardado, transporte, captura, edición y exportación
- **THEN** cada acción dispone de una entrada visible o un menú identificado y comunica sus límites de simulación
