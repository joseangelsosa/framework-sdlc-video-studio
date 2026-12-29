# Selección de modelos de IA

La implementación inicial se realizó antes de abrir este cambio SDLC. La persona señaló la omisión. Se han creado la ficha, los requisitos, el diseño y la revisión funcional para contrastar el trabajo existente. Las fechas del registro corresponden a su registro actual. La secuencia previa no puede acreditarse como una implementación iniciada después de la revisión.

Pendiente verificar los escenarios mediante la interfaz, ejecutar las comprobaciones y revisar la candidata.

## Revisión

Se corrigió la conservación del historial cuando solo cambia la lista de modelos. Se verificó el identificador de modelo en la petición y la lectura de un archivo anterior sin lista. El revisor comprobó los recorridos de selección y edición mediante simulación de NiceGUI.

Las comprobaciones configuradas de unidades y OpenSpec pasan. Quedan pendientes pruebas automatizadas de los recorridos completos de interfaz y resolver el posible guardado parcial si falla la escritura de la conexión tras guardar preferencias generales. Se agotaron los dos ciclos de corrección. La candidata queda bloqueada para aceptación.

## Corrección autorizada

La persona autorizó un ciclo adicional para este cambio. Se elevó temporalmente el límite de proyecto a tres para reservar el ciclo y se restauró a dos después de la reserva. Se guarda la conexión antes de confirmar preferencias y se restaura si la confirmación falla. Se añadió una prueba de interfaz con NiceGUI simulado para guardar, reabrir y cambiar el modelo conservando los turnos, además de pruebas de fallos de guardado.

## Resultado de revisión

La candidata eb3ae01a94b497e480eafbfb8fd5342a7a37cadfb1e01687cb60d532b57fa7dd supera el gate. Pasaron 301 pruebas sin omisiones y OpenSpec estricto. La matriz QA vincula los tres escenarios a pruebas de interfaz simulada. La revisión técnica confirmó recuperación de archivos inválidos, conflictos y restauración con saltos de línea de Windows simulados. La protección entre procesos es optimista y no serializa escrituras simultáneas. Quedan pendientes la aceptación humana y la prueba con el middleware real. Se inició una instancia independiente en http://127.0.0.1:8082.
