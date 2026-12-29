# Captura rápida de pantalla

La barra de Montaje ofrece captura de imagen y vídeo de una región compartida. Imagen es la opción inicial. El vídeo se graba sin audio y se inserta al detenerlo. La posición usa el cursor temporal y la frontera próxima cuando hay un visual ocupado.

## Decisiones y revisión

Principal revisó la ficha, propuesta, diseño, requisitos y escenarios sin dudas funcionales pendientes. La captura usa el selector de superficie del navegador y requiere localhost o conexión segura. Las imágenes duran dos segundos. Se conservan enlaces e historial y el guardado habitual incluye los recursos.

Se reutilizaron el cargador y las reglas de desplazamiento. Se actualizaron el catálogo de operaciones, la ayuda en español e inglés y el alcance funcional. SemVer menor propuesto por la nueva función compatible.

## Verificaciones

OpenSpec estricto valida los 40 elementos. La ayuda de screen-capture y timeline cambió según la comprobación del proyecto. El modal y Cancelar se comprobaron en un navegador con un proyecto temporal. El flujo de selección, grabación e inserción se probó con superficies simuladas y con FFmpeg para el vídeo.

La suite descubrió 285 pruebas, ejecutó y superó 284 y omitió una prueba previa de subtítulos portables porque falta Pillow en .venv. El control SDLC considera la omisión bloqueante. Se solicitó autorización específica para instalar la dependencia declarada. La captura real de pantalla requiere permiso del sistema y del navegador y queda pendiente de prueba manual.

La validación global detectó un propósito TBD preexistente en portable-installation. Se completó su texto para recuperar la validación estricta. Se reservaron dos ciclos de corrección para el entorno de Python y el propósito OpenSpec.

## Candidata

La revisión de principal y la matriz QA se registran en review.json y qa-coverage.json. La candidata queda pendiente de aceptación humana. No se ha realizado commit ni publicación.

## Ampliación solicitada

La imagen de una ventana compartida se inserta al conceder el permiso. Las demás superficies de imagen mantienen el arrastre. El vídeo completo empieza al compartir. El vídeo parcial permite mover las cuatro esquinas o el marco y requiere Confirmar región. Se elige el tipo de vídeo antes del selector nativo porque la API del navegador entrega una superficie completa.

Las pruebas de navegador simuladas cubren ambos modos, las cuatro esquinas y la captura de ventana. Se verificaron en un navegador los modales de elección y cancelación. OpenSpec estricto pasa. La suite ejecutó y superó 284 pruebas y omitió la prueba de Pillow ya indicada. El control SDLC sigue bloqueado por esa omisión.

## Verificación final

La persona autorizó instalar Pillow en .venv. Se instaló Pillow 12.3.0 y se ejecutaron 285 pruebas, todas superadas y sin omisiones. OpenSpec estricto pasó. La captura real de pantalla sigue pendiente de comprobación con permiso del navegador.

## Aceptación y cierre

La persona aceptó la candidata `c9d9cd222aec8bb0869f1eb35d754aca1ae239887faa613d3b79ce8b48887f11` con «revisado. apruebo. guarda, commit, push». El control de aceptación fue correcto. OpenSpec sincronizó y archivó el cambio en `openspec/changes/archive/2026-12-29-captura-rapida-pantalla`. Se completó el propósito de la nueva especificación para la validación estricta.
