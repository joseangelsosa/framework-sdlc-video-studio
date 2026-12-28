# profile-cards Specification

## Purpose
Presentar y gestionar los perfiles de IA mediante tarjetas en el centro y en la preparación de sesiones.

## Requirements

### Requirement: Tarjetas de perfil
La aplicación SHALL mostrar los perfiles como tarjetas con acciones en el centro y en el paso 2.

#### Scenario: Elegir en paso 2
- **WHEN** la persona elige una tarjeta en el paso 2
- **THEN** el prompt utiliza ese perfil y se conserva la preparación disponible

#### Scenario: Copiar perfil
- **WHEN** la persona pulsa Copiar en una tarjeta
- **THEN** aparece una tarjeta nueva con identificador propio y las mismas instrucciones

#### Scenario: Editar y restaurar
- **WHEN** se edita o restaura un perfil incluido
- **THEN** se guarda el cambio y se actualizan las tarjetas
