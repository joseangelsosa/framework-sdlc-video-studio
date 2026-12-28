# Sesiones desde vídeo

## Alcance
Nuevo flujo de creación desde una grabación con prompt, transcripción opcional, elección de idioma en la IA, ZIP y montaje editable. Se mantiene la creación desde imágenes.

## Decisiones
La IA selecciona intervalos y decide conservar audio cuando coinciden los idiomas. Si difieren, traduce el guion y se silencia el audio de origen. La voz se ajusta al intervalo al generarse. La síntesis local disponible admite es, en-US y en-GB. Los guiones demasiado largos se rechazan para evitar una aceleración excesiva.

## Implementación
El contrato session.json referencia un vídeo compartido y dos cortinillas. El importador valida rutas, recursos e intervalos y elimina la copia de trabajo si falla. La interfaz permite copiar el prompt y cargar el ZIP. Se actualizó la ayuda y el alcance funcional.

## Comprobaciones
La suite unitaria y OpenSpec estricto pasaron con el entorno virtual del proyecto. La referencia de ayuda se comprobó para getting-started y session-video. La matriz QA vincula escenarios y decisiones a pruebas ejecutadas.

El primer intento con Python global carecía de NiceGUI y httpx. Una prueba de interfaz detectó una incompatibilidad en la llamada al sintetizador. Se conservó la firma anterior para escenas sin ajuste temporal y se repitieron las comprobaciones. Se usaron dos ciclos.

## Revisión
Se contrastaron las reglas de audio, tiempos, persistencia y errores con el código. Las pruebas nuevas de importación usan una consulta de vídeo controlada. No se ejecutó una IA externa ni una síntesis real de Kokoro. La candidata queda preparada para aceptación humana.

## Cierre 1.3.0
Aceptación explícita de la entrega tras probar imágenes y vídeo. Especificación archivada en `openspec/changes/archive/2026-12-28-sesiones-desde-video`.
