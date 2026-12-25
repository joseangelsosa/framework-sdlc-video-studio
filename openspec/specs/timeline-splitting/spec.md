# timeline-splitting Specification

## Purpose
Definir la división de clips y la conservación de sus enlaces e intervalos fuente.

## Requirements

### Requirement: División de clips editables
La aplicación SHALL dividir en la marca temporal los clips seleccionados y sus clips enlazados que atraviesen la marca, conservando posiciones y referencias a los intervalos fuente. Los clips que no atraviesen la marca permanecerán intactos y se informará de ello. Se admitirán música y grupos de subtítulos.

#### Scenario: Cortar y quitar una parte
- **WHEN** se divide dos veces un vídeo con audio enlazado, se seleccionan y borran los fragmentos intermedios y se mueve el fragmento posterior
- **THEN** quedan los tramos fuente correctos, los fragmentos restantes conservan sus enlaces y el montaje respeta sus posiciones

#### Scenario: Enlace fuera de la marca
- **WHEN** un clip enlazado no atraviesa la marca
- **THEN** permanece intacto y se informa de que no se dividió

#### Scenario: Recortes de voz y subtítulos desplazados
- **WHEN** se divide una voz o grupo de subtítulos con su desplazamiento separado
- **THEN** también se divide el otro en el instante equivalente de su fuente y se conserva el desplazamiento

### Requirement: Guion y subtítulos al dividir
La aplicación SHALL conservar el guion en ambas partes y dividir los subtítulos por sus tiempos; una frase atravesada se conservará en ambos fragmentos visibles. Al regenerar voz mantendrá cortes y posiciones y avisará si la nueva duración no encaja.

#### Scenario: Frase atravesada
- **WHEN** un corte atraviesa una frase de subtítulo
- **THEN** ambos fragmentos visibles conservan la frase en sus respectivos intervalos

#### Scenario: Edición de una frase dividida
- **WHEN** se edita el texto de una frase atravesada por un corte
- **THEN** solo cambia la copia de ese fragmento

#### Scenario: Voz regenerada demasiado corta
- **WHEN** la voz regenerada no cubre un tramo fuente usado
- **THEN** se conserva la grabación anterior, se informa y se puede reintentar sin alterar el montaje; cualquier tramo que aquella tampoco cubra se reproduce en silencio

#### Scenario: Borrar selección
- **WHEN** se elimina una selección de fragmentos
- **THEN** solo se eliminan los clips seleccionados y los restantes no se mueven

### Requirement: Regeneración independiente de fragmentos
La aplicación SHALL permitir editar y regenerar la voz de un fragmento independientemente de los demás, conservando su intervalo fuente y posición. Si la nueva voz no cubre el intervalo usado, conservará la anterior y avisará.

#### Scenario: Regenerar un fragmento editado
- **WHEN** se modifica el guion de un fragmento y se regenera su voz
- **THEN** solo cambia su narración, sin alterar los demás fragmentos ni sus tiempos

#### Scenario: Regeneración insuficiente
- **WHEN** la voz nueva no cubre el intervalo fuente del fragmento
- **THEN** se conserva su grabación anterior y se informa del problema
