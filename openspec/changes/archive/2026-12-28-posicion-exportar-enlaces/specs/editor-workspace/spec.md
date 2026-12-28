## MODIFIED Requirements
### Requirement: Marco de edición
La interfaz SHALL mantener un marco centrado de 16:9 con un tamaño mínimo y desplazamiento de toda la aplicación en ventanas pequeñas.
#### Scenario: Cambiar tamaño
- **WHEN** cambia el tamaño de la ventana
- **THEN** el marco conserva 16:9 y permite desplazarse si no cabe
#### Scenario: Acciones de salida
- **WHEN** se abre un proyecto en el editor
- **THEN** Exportar se muestra a la derecha del transporte del visor
