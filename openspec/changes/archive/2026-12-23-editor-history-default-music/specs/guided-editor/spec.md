## ADDED Requirements

### Requirement: Música inicial
Los proyectos nuevos SHALL usar el audio local 642002 como música inicial y conservar su procedencia sin solicitar una descarga a Pixabay.

#### Scenario: Proyecto nuevo
- **WHEN** se crea un proyecto
- **THEN** se asigna la pista inicial y se conserva su procedencia

#### Scenario: Proyecto existente
- **WHEN** se abre un proyecto con música elegida
- **THEN** se conserva su elección

#### Scenario: Recurso inicial ausente
- **WHEN** falta el audio local inicial
- **THEN** se informa del problema y se permite importar otro archivo

### Requirement: Importación de música
El modal SHALL ofrecer enlaces a pistas recomendadas de Pixabay, instrucciones para descargarlas y una zona para arrastrar o seleccionar un archivo de audio local.

#### Scenario: Importar audio
- **WHEN** el usuario descarga una pista desde el enlace y arrastra un archivo válido
- **THEN** el editor copia el audio al proyecto y lo utiliza como música

#### Scenario: Archivo inválido
- **WHEN** el archivo no es un audio compatible o no puede leerse
- **THEN** se informa del problema y se conserva la música anterior

### Requirement: Borrado independiente
El editor SHALL eliminar con Delete o Backspace los clips seleccionados y conservar las posiciones de los restantes.

#### Scenario: Clip enlazado
- **WHEN** se elimina una imagen seleccionada enlazada a una voz
- **THEN** desaparece la imagen y la voz permanece en su posición

#### Scenario: Selección múltiple
- **WHEN** se eliminan varios clips seleccionados
- **THEN** solo desaparecen esos clips y los huecos permanecen

### Requirement: Historial de edición
El editor SHALL permitir deshacer y rehacer hasta diez acciones mediante flechas y los atajos Ctrl o Command con Z o Y.

#### Scenario: Recuperar borrado
- **WHEN** se borra un clip y se deshace y rehace la acción
- **THEN** se recupera y vuelve a eliminar sin mover otros clips

#### Scenario: Límite y nueva edición
- **WHEN** se superan diez acciones o se edita después de deshacer
- **THEN** se descarta la acción más antigua o se elimina la rama de rehacer respectivamente

#### Scenario: Cambiar de proyecto
- **WHEN** se abre otro proyecto
- **THEN** el historial empieza vacío

### Requirement: Descripciones del historial
Cada entrada del historial SHALL mostrar un icono de operación y una descripción breve del elemento afectado. El editor SHALL mantener un catálogo central de operaciones y usar texto compacto en la lista.

#### Scenario: Editar un bloque
- **WHEN** se modifica el guion del bloque 2
- **THEN** aparece el icono de edición con una descripción que identifica Bloque 2

#### Scenario: Eliminar varios clips
- **WHEN** se eliminan varios clips
- **THEN** aparece el icono de borrado y una descripción con el tipo de elemento y la cantidad

#### Scenario: Nueva operación
- **WHEN** se incorpora una acción que guarda cambios en el editor
- **THEN** el catálogo y su documentación incluyen su icono y forma de identificar el elemento

### Requirement: Espacio para el historial
El editor SHALL mostrar el historial abajo a la derecha y limitar el desplazamiento de las pistas a su área disponible.

#### Scenario: Reducir ventana
- **WHEN** se reduce la ventana dentro del marco del editor
- **THEN** el historial sigue visible y las pistas se desplazan dentro de su área

### Requirement: Intervalo automático con música
El intervalo automático SHALL incluir los límites de imagen, voz y música.

#### Scenario: Música al inicio
- **WHEN** se desplaza el primer bloque de imagen y voz y la música permanece en cero
- **THEN** el inicio automático permanece en cero

#### Scenario: Música al final
- **WHEN** la música termina después del último bloque
- **THEN** el fin automático incluye la música

#### Scenario: Intervalo manual
- **WHEN** el usuario fija una marca manual
- **THEN** los límites guardados se conservan hasta recuperar el ajuste automático
