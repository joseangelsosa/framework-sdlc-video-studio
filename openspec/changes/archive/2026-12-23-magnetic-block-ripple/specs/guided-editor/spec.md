# Spec Delta

## ADDED Requirements

### Requirement: Empuje en cadena
La aplicación SHALL desplazar los bloques afectados en la dirección del movimiento o de la ampliación para evitar solapamientos.

#### Scenario: Empuje hacia la derecha
- **WHEN** un bloque invade uno situado a su derecha
- **THEN** el vecino se desplaza y empuja a los siguientes si es necesario

#### Scenario: Empuje hacia la izquierda
- **WHEN** un bloque invade uno situado a su izquierda
- **THEN** el vecino y los anteriores se desplazan hasta dejar espacio

#### Scenario: Límite del inicio
- **WHEN** el empuje llevaría un bloque antes del fotograma cero
- **THEN** se limita el desplazamiento y se conservan los tiempos válidos

### Requirement: Enlace entre bloques
La aplicación SHALL permitir unir y separar bloques consecutivos mediante un símbolo en su frontera vertical.

#### Scenario: Mover bloques unidos
- **WHEN** se mueve un bloque con un enlace activo
- **THEN** los bloques unidos se desplazan juntos y conservan el contacto

#### Scenario: Ampliar un bloque unido
- **WHEN** se cambia el borde de un bloque unido a su vecino
- **THEN** el vecino conserva el contacto y los siguientes se desplazan si hace falta

#### Scenario: Romper y recuperar el enlace
- **WHEN** se rompe el enlace y después se recupera con un vecino elegido
- **THEN** los bloques pueden moverse por separado y al recuperar el enlace sus bordes quedan pegados

#### Scenario: Guardar enlaces
- **WHEN** se reabre el proyecto
- **THEN** se recuperan los enlaces y los tiempos resultantes

#### Scenario: Imagen y voz
- **WHEN** se desplaza un bloque con su enlace de imagen y voz activo
- **THEN** imagen y voz mantienen su posición relativa
