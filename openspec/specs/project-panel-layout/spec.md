# project-panel-layout Specification

## Purpose
Adaptar el tamaño de las tarjetas y el espacio del visor y montaje a la ventana disponible.

## Requirements

### Requirement: Tarjetas compactas
La aplicación SHALL presentar tarjetas cuadradas de tamaño limitado para las acciones de proyecto y creación.
#### Scenario: Ventana amplia
- **WHEN** aumenta el ancho de la ventana
- **THEN** las tarjetas dejan de crecer y las de creación son mayores que las del proyecto
#### Scenario: Ventana estrecha
- **WHEN** disminuye el ancho disponible
- **THEN** los paneles se reorganizan y las tarjetas conservan etiquetas legibles y acceso a sus acciones
#### Scenario: Estados de proyecto
- **WHEN** se abre o se cierra un proyecto
- **THEN** las tarjetas mantienen su estilo y las acciones secundarias se habilitan o deshabilitan según corresponda

### Requirement: Espacio de trabajo adaptable
La aplicación SHALL mantener el visor en 16:9 y reservar espacio para el montaje en una ventana de escritorio.
#### Scenario: Escritorio
- **WHEN** hay espacio suficiente
- **THEN** el montaje ocupa el espacio vertical restante bajo los paneles
#### Scenario: Altura reducida
- **WHEN** la ventana no dispone de altura suficiente
- **THEN** el contenido sigue accesible mediante desplazamiento
