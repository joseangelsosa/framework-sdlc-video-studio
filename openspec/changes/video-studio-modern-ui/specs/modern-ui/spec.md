## ADDED Requirements
### Requirement: Interfaz moderna independiente
La aplicación MUST ofrecer una entrada moderna junto a la original.

#### Scenario: Iniciar
- **WHEN** se ejecuta video_studio.ui_modern
- **THEN** se abre el espacio moderno y video_studio.ui sigue disponible sin cambios

#### Scenario: Editar proyecto
- **WHEN** se selecciona un recurso o clip del proyecto
- **THEN** el inspector y el montaje reflejan la selección y usan las operaciones del dominio

#### Scenario: Reproducir y guardar
- **WHEN** se reproduce, guarda o exporta un proyecto
- **THEN** se reutilizan el reloj, formato y motores existentes

#### Scenario: Adaptar espacio
- **WHEN** cambia el tamaño de ventana o un separador
- **THEN** los paneles se adaptan y los controles siguen accesibles
