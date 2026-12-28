## ADDED Requirements
### Requirement: Conexiones visibles entre pistas
El editor SHALL representar cada enlace de imagen y narración y de narración y subtítulos mediante una conexión distinguible entre sus clips. Los controles conservarán su función de activar o desactivar el enlace.
#### Scenario: Parejas y estados
- **WHEN** existen clips enlazables en las pistas fijas
- **THEN** cada conexión identifica sus extremos y distingue el estado desactivado
#### Scenario: Desplazar una pareja
- **WHEN** se mueve un clip durante la edición
- **THEN** la conexión sigue las posiciones de ambos extremos
