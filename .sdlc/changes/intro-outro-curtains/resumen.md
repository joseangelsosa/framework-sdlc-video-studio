# Cortinillas de apertura y cierre

El prompt solicita cortinillas para ambos extremos y deja a la IA elegir si comparten imagen. El contrato versión 2 identifica los roles opening, content y closing. Los proyectos manuales incluyen cortinillas de dos segundos sin voz y un bloque central editable. Al añadir bloques con el cierre automático al final, se insertan antes de él.

La importación rechaza roles inválidos y cortinillas con narración. La exportación conserva roles y duraciones. Se decidió permitir secuencias editadas sin cortinillas. El contrato anterior deja de admitirse.

La primera ejecución de pruebas encontró un paquete de prueba incompleto. Se reservó un ciclo y se añadieron las imágenes de apertura y cierre a la prueba.

## Verificación y revisión
107 pruebas superadas y OpenSpec validado en modo estricto. El servidor local respondió HTTP 200 y se detuvo después de la comprobación. La matriz QA vincula los cinco escenarios con pruebas ejecutadas.

La revisión funcional y técnica no presenta hallazgos bloqueantes. Se corrigieron los identificadores de la matriz QA tras la primera comprobación del control. Se consumieron dos ciclos de corrección.

Candidata 149c2f5c33a7be1126b1586cd02b0ebdfad092bcef9e3e832a98ec5a74f00b01. Control listo y aceptado por el responsable.

Se ajustó el prompt por indicación del responsable. La IA puede reutilizar la imagen y repetir su nombre en el JSON o generar dos distintas. Se repitieron las comprobaciones.

## Cierre
Decisión «vale, funciona perfecto. guardemos todo, commit y push de esta versión». Candidata aceptada c6006a00ea4a308e0c3b6ee6cd6aec4529f88290083712bee447ece6d9b44487. Archivo openspec/changes/archive/2026-12-23-intro-outro-curtains.
