# Escala y regla adaptables

El editor web admite 1 a 160 píxeles por segundo. El selector usa escala logarítmica y las lupas duplican o reducen a la mitad la escala. La regla elige intervalos redondos con al menos 64 píxeles entre etiquetas y muestra segundos sin sufijo. La escala se guarda con el proyecto.

Las comprobaciones unitarias y OpenSpec pasaron. Se verificaron límites, separación y reapertura. Se corrigió una prueba de audio cuyo fragmento dependía del nombre anterior de la función de zoom. Queda la revisión visual de la persona.

Se conservó una copia temporal del proyecto activo al reiniciar el servidor y se restauró la sesión. La revisión automática rechazó borrar esa copia, que permanece disponible en /private/var/folders/p9/xt793b311lv_y49nwvbfwwhr0000gn/T/session-f2fd383ff28d44cda4b0c073b379d0be.zip.
