## ADDED Requirements

### Requirement: Enlace de voz y subtítulos
El editor SHALL representar por cada narración disponible un grupo seleccionable de subtítulos con un símbolo de enlace independiente del enlace imagen-voz. El enlace estará activo por defecto también al abrir proyectos anteriores. Cambiarlo conservará la posición actual; los movimientos, recortes y cambios de enlace se guardarán y admitirán deshacer/repetir. Los grupos de subtítulos permitirán eliminar la selección conservando la voz.

#### Scenario: Control y movimiento transitivo
- **WHEN** ambas conexiones están activas y se desplaza cualquiera de los tres clips asociados
- **THEN** se conserva la distancia entre imagen, voz y subtítulos; cada conexión se puede desactivar independientemente

#### Scenario: Reconectar y deshacer
- **WHEN** se desplaza un grupo separado, se recupera el enlace y se deshace la acción
- **THEN** se conserva la posición al reconectar y se recupera el estado precedente al deshacer

#### Scenario: Borrar subtítulos
- **WHEN** se borra un grupo de subtítulos seleccionado
- **THEN** se conserva el audio y el resto de clips y se puede deshacer

### Requirement: Activación de música
La pista de música SHALL comenzar activada y ofrecer el mismo icono de activación que la pista de subtítulos. Su estado SHALL guardarse, admitir deshacer y respetarse en la vista previa y exportación. Desactivar la pista conserva su recurso, posiciones, volumen y límites de montaje y omite la mezcla y validación de su audio para la salida.

#### Scenario: Activar y desactivar música
- **WHEN** se pulsa el icono de música y se genera la salida
- **THEN** la música se incluye solo al estar activa y conserva sus ajustes para reactivarla

#### Scenario: Música pendiente desactivada
- **WHEN** una música pendiente está desactivada
- **THEN** no impide exportar las demás pistas válidas

#### Scenario: Preferencia de música guardada
- **WHEN** se guarda y reabre un proyecto con la música desactivada
- **THEN** se recupera el estado y los proyectos anteriores sin preferencia tienen música activada
