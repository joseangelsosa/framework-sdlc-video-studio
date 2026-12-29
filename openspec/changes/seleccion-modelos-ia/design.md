## Patrones de diseño

La configuración local conserva los nombres y el chat consume esa lista. El adaptador HTTP recibe el identificador seleccionado. Verificar la separación mediante pruebas de persistencia y selección.

La lista se edita con un nombre por línea. Se eliminan entradas vacías y duplicadas al guardar. El modelo anterior se convierte en el primer elemento de la lista al leer. El chat usa el primer modelo inicialmente y permite cambiarlo durante la conversación.
