# Transcripciones de documentos

## Resultado
El paso 3 admite VTT, DOC y DOCX de hasta 5 MiB. El texto se incorpora al prompt y conserva los tiempos del VTT. Sustituir o quitar la transcripción invalida la respuesta anterior.

## Límites
DOC requiere textutil o antiword. DOCX se lee localmente. El texto admite hasta 150.000 caracteres.

## Revisión
La sintaxis, OpenSpec estricto y la actualización de la ayuda son correctos. Queda pendiente comprobar la carga y el prompt en escritorio. No se ejecutó la suite de pruebas.

## Versión
Funcionalidad compatible de nivel menor.

## Cierre de la candidata 1.3.0rc2

La persona confirmó el funcionamiento en escritorio y solicitó cerrar y publicar. Candidata aceptada fde3ed7009da4039440df85fe73f160d94c2f3a2b46e101333835468d4b43b2e. OpenSpec archivado en openspec/changes/archive/2026-12-28-transcripciones-documentos. La suite completa pasó con 235 pruebas y OpenSpec estricto fue correcto.
