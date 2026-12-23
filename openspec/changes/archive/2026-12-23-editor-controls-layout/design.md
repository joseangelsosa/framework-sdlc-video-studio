# Diseño

## Contexto

La interfaz NiceGUI y las pistas HTML comparten el espacio de edición. El proyecto activo, su historial y sus ajustes ya tienen mecanismos de guardado.

## Objetivos y límites

Reorganizar la interfaz y conservar los comportamientos existentes. Editar vídeo se reserva para una futura función de importación y edición de vídeo. No se modifica el modelo de proyecto ni el motor de renderizado.

## Decisiones

- Distribuir los tres bloques superiores con CSS y mantener la línea de tiempo y el historial en su contenedor actual.
- Usar diálogos NiceGUI para los niveles, con los mecanismos existentes de guardado e historial. Situar sus botones junto a las pistas mediante la integración de controles con las filas del montaje.
- Reutilizar el selector musical y las acciones de montaje. El zoom conserva sus límites y actualiza la escala sin editar el proyecto.
- Configurar las descripciones con un retardo explícito de hasta 500 ms y nombres accesibles. Evitar depender del retardo del título nativo del navegador.

## Riesgos y comprobaciones

- La alineación de controles y pistas puede variar al desplazar la línea de tiempo. Comprobarla con desplazamiento y tamaños de ventana distintos.
- Los diálogos pueden generar entradas repetidas de historial. Comprobar el guardado y la recuperación de cada volumen.
- La visibilidad de descripciones depende de la interfaz del navegador. Verificar el retardo configurado y su presentación real en navegador.
