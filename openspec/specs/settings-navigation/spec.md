# settings-navigation Specification

## Purpose
Organizar la configuración de la aplicación y los valores de proyectos nuevos en grupos accesibles.

## Requirements

### Requirement: Navegación de configuración
La aplicación SHALL agrupar las preferencias por función y mostrar el grupo seleccionado.
#### Scenario: Seleccionar categoría
- **WHEN** la persona elige una categoría del menú
- **THEN** se identifica la categoría activa y se muestran sus controles
#### Scenario: Conservar cambios al navegar
- **WHEN** se modifica un campo y se cambia de categoría
- **THEN** el valor editado permanece al regresar
#### Scenario: Volver del gestor de perfiles
- **WHEN** se elige un perfil en su gestor con cambios pendientes en otro grupo
- **THEN** se conserva el borrador y guardar respeta el perfil elegido salvo que se edite en el diálogo
#### Scenario: Editar instrucciones por separado
- **WHEN** se guarda una instrucción en su editor y se cancelan las preferencias
- **THEN** la instrucción se conserva y los cambios de preferencias se descartan
#### Scenario: Ventana estrecha
- **WHEN** el ancho disponible no permite el menú lateral
- **THEN** la navegación se coloca encima y los campos y acciones siguen siendo accesibles

### Requirement: Lectura y guardado
El diálogo SHALL mostrar etiquetas completas y acciones claras.
#### Scenario: Leer campos
- **WHEN** se muestra un grupo en ES o EN
- **THEN** las etiquetas se leen completas sobre los campos y conservan su nombre accesible
#### Scenario: Guardar grupos
- **WHEN** se pulsa Guardar configuración desde cualquier grupo
- **THEN** se validan y guardan los cambios de todos los grupos y se cierra el diálogo
#### Scenario: Cancelar cambios
- **WHEN** se pulsa Cancelar
- **THEN** se cierra el diálogo y se descarta el borrador del formulario
#### Scenario: Corregir un error
- **WHEN** se intenta guardar un valor inválido desde otro grupo
- **THEN** se muestra el grupo que requiere corrección y se conserva el borrador
