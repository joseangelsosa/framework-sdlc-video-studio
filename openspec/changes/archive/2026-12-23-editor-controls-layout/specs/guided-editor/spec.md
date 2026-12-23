# Spec Delta

## MODIFIED Requirements

### Requirement: Pasos visibles
La aplicación SHALL mostrar las pistas debajo de los tres bloques superiores, con el título en Proyecto, la vista previa en su bloque y desplazamiento horizontal de la línea de tiempo.

#### Scenario: Proyecto recién importado
- **WHEN** se abre un proyecto
- **THEN** el título, la vista previa y las pistas están visibles en la pantalla principal

#### Scenario: Exportar
- **WHEN** se pulsa Exportar
- **THEN** se ofrecen la resolución y la exportación del proyecto activo

### Requirement: Volúmenes independientes
La aplicación SHALL ofrecer botones junto a las pistas de voz y música que abren un modal de ajuste independiente entre 0 y 100 %, con valores iniciales de 100 % y 20 % respectivamente.

#### Scenario: Guardar niveles
- **WHEN** se cambian los niveles y se reabre el proyecto
- **THEN** se recuperan los valores guardados

#### Scenario: Ajustar voz
- **WHEN** se abre el botón de voz y se cambia su volumen
- **THEN** se actualiza la voz, se conserva la música y el cambio admite deshacer

#### Scenario: Ajustar música
- **WHEN** se abre el botón de música y se cambia su volumen
- **THEN** se actualiza la música, se conserva la voz y el cambio admite deshacer

#### Scenario: Controles cerrados
- **WHEN** no hay un modal de volumen abierto
- **THEN** los deslizadores de volumen permanecen ocultos

## ADDED Requirements

### Requirement: Herramientas de montaje
El editor SHALL ofrecer botones discretos de lupa para ampliar y reducir la escala sin barra, y las acciones Añadir bloque y Reintentar pendientes en la barra de Montaje.

#### Scenario: Cambiar zoom
- **WHEN** se pulsa una lupa
- **THEN** cambia la escala dentro de sus límites sin modificar los tiempos guardados

#### Scenario: Acciones de montaje
- **WHEN** se pulsa Añadir bloque o Reintentar pendientes
- **THEN** se ejecuta la acción correspondiente del proyecto activo

### Requirement: Acceso a música
El editor SHALL ofrecer Añadir música antes de la pista de música y abrir el selector existente al pulsarlo.

#### Scenario: Abrir selector
- **WHEN** se pulsa Añadir música
- **THEN** se abre el selector de música

#### Scenario: Cancelar o fallar
- **WHEN** se cancela el selector o falla la importación
- **THEN** se conserva la música anterior

### Requirement: Descripciones rápidas
Los botones del editor SHALL mostrar su descripción en un máximo de 500 ms al mantener el puntero encima y disponer de un nombre accesible.

#### Scenario: Consultar una descripción
- **WHEN** el puntero permanece sobre un botón
- **THEN** su descripción aparece en un máximo de 500 ms

#### Scenario: Acceso asistido
- **WHEN** una tecnología de asistencia identifica un botón
- **THEN** dispone de su nombre accesible
