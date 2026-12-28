# Diseño
Cada elemento nativo se posiciona al activarse o después de una parada explícita. Durante la reproducción no se busca por pequeñas diferencias con el reloj de animación. El transporte detiene las pistas al entrar en espera, evitando paradas repetidas.
## Patrones de diseño
Se mantiene separado el transporte visual de la salida nativa. Las pruebas simulan retrasos y verifican las llamadas a los medios.
