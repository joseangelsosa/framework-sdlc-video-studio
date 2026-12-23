## MODIFIED Requirements

### Requirement: Pasos visibles
La aplicación SHALL mostrar las pistas debajo de los tres bloques superiores, con el título en Proyecto, los controles directos Abrir proyecto y Guardar proyecto, la vista previa en su bloque y desplazamiento horizontal de la línea de tiempo. Los ajustes locales de herramientas estarán fuera del panel del proyecto.

#### Scenario: Proyecto recién importado
- **WHEN** se importa el contenido o se abre un proyecto
- **THEN** el título, Abrir y Guardar, la vista previa y las pistas están visibles, sin el modal anterior de creación manual

#### Scenario: Exportar
- **WHEN** se pulsa Exportar
- **THEN** se ofrecen la resolución y la exportación del proyecto activo

## ADDED Requirements

### Requirement: Estado de edición y cambios pendientes
La aplicación SHALL incluir en el ZIP la posición del cursor, selección, escala del montaje y resolución de salida, además de todos los parámetros existentes. SHALL advertir antes de sustituir o cerrar una sesión con cambios sin guardar y permitir cancelar el cambio. El historial y la vista previa empiezan de nuevo al abrir.

#### Scenario: Recuperar selección y escala
- **WHEN** se guarda un montaje con clips seleccionados, escala modificada y resolución elegida y se vuelve a abrir
- **THEN** se restauran cursor, selección, escala y resolución junto a los valores del proyecto

#### Scenario: Cambios pendientes
- **WHEN** el montaje cambia después de guardar y se intenta abrir otro o cerrar la página
- **THEN** se advierte antes de perder el trabajo temporal y se permite mantener el montaje
