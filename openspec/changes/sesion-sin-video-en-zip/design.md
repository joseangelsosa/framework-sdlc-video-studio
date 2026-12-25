# Diseño
Cada preparación recibe un identificador local y una duración. El prompt incluye ambos y solicita devolverlos en session.json junto a los intervalos, el idioma y las cortinillas. El ZIP de versión 2 no necesita vídeo. La importación exige el original de esa preparación y verifica identificador y duración antes de copiarlo al proyecto. El modal permanece abierto hasta que la persona lo cierre. La entrega a la IA utiliza copia del prompt y descarga de la copia ligera.

## Patrones de diseño
Separar contrato y validación del importador de la interfaz. Reutilizar la preparación multimedia y el modelo de clips. Simular una respuesta de IA sin vídeo y comprobar los recursos y tiempos del proyecto.
