# Diseño

Los enlaces entre bloques se guardan por identificador de escena. Se muestran en la frontera vertical de dos bloques. El enlace de imagen y voz sigue siendo independiente.

Mover un bloque desplaza los bloques unidos a él. Cuando invade otro bloque de la pista, el desplazamiento se propaga en la dirección del gesto hasta encontrar espacio. Al cambiar un borde, los vecinos unidos a ese borde conservan el contacto. La operación se aplica de forma conjunta tras validar los límites.

Los huecos sin enlace se conservan hasta que el movimiento los ocupa. Recuperar un enlace alinea los bordes del vecino elegido. La música conserva su pista independiente.
