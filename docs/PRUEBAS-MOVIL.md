# Suite visual desde el móvil

La skill `ver-prueba-en-directo` usa el registro `visor.scenarios.json`.
La suite `editor-movil` abre un editor aislado y recorre Nuevo, Abrir,
Subtítulos, configuración de proyectos y la vista de 390 píxeles. No abre
proyectos personales. El servidor temporal se cierra al terminar y caduca
si se abandona la preparación.

Comprueba primero `visor-pruebas integrate doctor`. Tailscale debe estar
conectado en el Mac y el móvil en la misma red privada. Consulta el README de
visor-pruebas para los requisitos de Serve.

```sh
visor-pruebas integrate list --project "$PWD"
visor-pruebas integrate open --project "$PWD" --scenario editor-movil --request "$(uuidgen)"
```

Abre inmediatamente el campo `invitation` en el móvil. Es de un solo uso y
caduca a los 60 segundos. La sesión dura como máximo 15 minutos. El visor
muestra una pestaña de prueba, sin acceso interactivo al editor del Mac.
La suite empieza al recibirse el primer fotograma y cierra el directo al terminar.

```sh
visor-pruebas integrate wait --session ID_SESION --after 0 --timeout 60
visor-pruebas integrate status --session ID_SESION
```
