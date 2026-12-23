# Mantenimiento de la ayuda

La ayuda visible se encuentra en `video_studio/help_topics.json`. Cada tema tiene un `id` estable, una categoría, un título, un cuerpo Markdown y una lista de identificadores relacionados. El catálogo se incluye en el paquete de la aplicación.

## Cada cambio funcional

Antes de editar la ayuda, guarda una referencia de los temas. Usa una ruta temporal única para cada cambio.

```sh
python3 tools/check_help_updates.py snapshot --baseline /tmp/video-studio-ayuda-mi-cambio.json
```

Actualiza los temas afectados con los controles, pasos, valores iniciales y excepciones. Crea un tema si aparece una función nueva. Retira las instrucciones que ya no correspondan. Mantén los identificadores existentes cuando cambie el título y actualiza las referencias en `related` si retiras un tema.

Durante la revisión, comprueba los identificadores afectados. Repite `--topic` para cada tema.

```sh
python3 tools/check_help_updates.py check --baseline /tmp/video-studio-ayuda-mi-cambio.json --topic timeline --topic links
.venv/bin/python -B -m unittest discover -s tests -p 'test_help*.py'
```

La comprobación falla si un tema declarado sigue igual o no existe. La revisión debe comprobar también que los temas declarados cubren el comportamiento nuevo y que las instrucciones son correctas. Los cambios exclusivamente técnicos sin efecto funcional no requieren modificar la ayuda.

El script pertenece a Video Studio y se ejecuta siguiendo las instrucciones de AGENTS.md. No requiere modificar el framework SDLC.

## Ayuda contextual

`create_help_center()` devuelve la función `open_help`. Para añadir ayuda a un control, conecta su botón a `open_help("subtitles")` o al identificador correspondiente. `open_help()` abre el índice general. Un identificador desconocido abre el índice.

Los identificadores y enlaces relacionados se validan en las pruebas del catálogo. La función de apertura se comparte dentro de la sesión del editor.
