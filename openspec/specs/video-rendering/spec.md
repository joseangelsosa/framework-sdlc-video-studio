# video-rendering Specification

## Purpose
Produce vídeos locales reproducibles a partir de las imágenes y narraciones ordenadas del proyecto.

## Requirements

### Requirement: Exportación determinista
La aplicación SHALL montar la línea de tiempo guardada y exportar MP4 con H.264 y AAC a 30 fps. La resolución final predeterminada será 720p, con opciones inferiores y 1024 píxeles de ancho. Las imágenes y vídeos conservarán sus proporciones mediante bandas cuando sea necesario. Los clips divididos usarán sus intervalos fuente y se mezclará el audio de vídeo activo con voz y música.

#### Scenario: Dos escenas completas
- **WHEN** se exportan dos escenas completas en su orden inicial
- **THEN** el vídeo contiene sus imágenes y narraciones en el orden indicado con la duración correspondiente

#### Scenario: Dos bloques editados
- **WHEN** se exportan bloques de imagen y vídeo con tiempos y cortes ajustados
- **THEN** la salida contiene los tramos fuente correctos en sus posiciones temporales y sus audios activos

#### Scenario: Salida solo con audio
- **WHEN** se genera un proyecto sin clips visuales y con audio activo
- **THEN** la salida muestra negro durante el intervalo de los audios activos

#### Scenario: Fallo de montaje
- **WHEN** FFmpeg falla o no está disponible
- **THEN** la aplicación comunica el error y evita presentar un archivo incompleto como resultado

### Requirement: Disolución entre imágenes
La aplicación SHALL aplicar en vista previa y exportación una disolución configurable por frontera entre clips visuales contiguos, incluidos vídeos e imágenes. Por defecto estará activa, durará como máximo medio segundo, limitada para clips cortos, y conservará la duración de la línea de tiempo. Si faltan fotogramas de fuente mantendrá el fotograma de borde; no aplicará transición sonora automática.

#### Scenario: Imágenes consecutivas
- **WHEN** dos clips visuales se encuentran sin hueco y su disolución está activa
- **THEN** el visual anterior se desvanece mientras aparece el siguiente sin cambiar la duración

#### Scenario: Disolución desactivada
- **WHEN** se desactiva la disolución de una frontera
- **THEN** la vista previa y la exportación muestran un corte directo en esa frontera

#### Scenario: Separación y reencuentro
- **WHEN** se desactiva una disolución, se separan los fragmentos y después vuelven a quedar juntos
- **THEN** la disolución de esa misma pareja sigue desactivada

#### Scenario: Hueco temporal
- **WHEN** existe un hueco entre clips visuales
- **THEN** se conserva el fondo negro del hueco

### Requirement: Mezcla de música y voz
La aplicación SHALL aplicar los niveles de voz y música a la vista previa y a la exportación, limitando la música a la duración del montaje.

#### Scenario: Música corta
- **WHEN** la música termina antes que su tramo en la línea de tiempo
- **THEN** se repite hasta el final del tramo sin alargar el vídeo

#### Scenario: Niveles iniciales
- **WHEN** se monta un proyecto con los niveles predeterminados
- **THEN** la ganancia de voz es 1 y la de música es 0.2

### Requirement: Vista previa bajo demanda

La aplicación SHALL ofrecer una acción Reload para generar y reproducir una vista previa MP4 de baja resolución y compresión rápida. Indicará cuándo los cambios aún no están incluidos en el visor.

#### Scenario: Recargar cambios
- **WHEN** se ajusta un tiempo y se pulsa Reload
- **THEN** el visor muestra la nueva versión comprimida al terminar el montaje

#### Scenario: Cambios durante el montaje
- **WHEN** se edita la línea de tiempo mientras se genera una vista previa
- **THEN** la aplicación indica que quedan cambios pendientes de recargar
