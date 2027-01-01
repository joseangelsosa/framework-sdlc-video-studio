# Mantener el sitio de producto

## Contenido

GitHub Pages sirve exclusivamente `site/`. La página principal está en `site/index.html` y la bitácora pública en `site/bitacora.html`. La bitácora de trabajo y sus fuentes están en [BITACORA-PRODUCTO.md](BITACORA-PRODUCTO.md) y [INVENTARIO-SDLC.md](INVENTARIO-SDLC.md).

El flujo `.github/workflows/pages.yml` despliega el sitio al cambiar sus archivos en `main`. En la configuración de Pages del repositorio, el origen debe ser GitHub Actions. El repositorio conserva su visibilidad actual. La disponibilidad pública o privada de Pages depende del plan y la configuración de GitHub.

## Actualizar el plan

Revisa CHANGELOG, los requisitos en `openspec/specs`, las propuestas y los resúmenes de `.sdlc/changes`. Actualiza el plan de producto y la versión pública de la bitácora. Regenera el inventario con

```sh
python3 tools/build_product_inventory.py
```

## Regenerar las demostraciones

Los ZIP de `site/examples` son proyectos sintéticos que se abren con **Abrir proyecto**. Contienen ilustraciones originales creadas por el script y narraciones sintetizadas localmente. Para regenerarlos se necesita macOS con la voz Mónica, FFmpeg, Pillow y el entorno de Video Studio.

```sh
.venv/bin/python -B tools/build_product_demo.py
```

El script escribe de nuevo los dos ZIP. Revisa las narraciones y las imágenes antes de publicar. No uses proyectos de trabajo privados como material de demostración.

## Regenerar capturas

Inicia el editor local en una terminal

```sh
VIDEO_STUDIO_NO_BROWSER=1 VIDEO_STUDIO_PORT=18765 .venv/bin/python -B -c 'from video_studio.web_editor.app import main; main()'
```

En otra terminal, con Playwright y Chrome disponibles, indica las rutas correspondientes

```sh
PLAYWRIGHT_MODULE=/ruta/a/playwright CHROME_EXECUTABLE="/ruta/a/Chrome" node tools/capture_product_demo.cjs
.venv/bin/python -B tools/optimize_product_captures.py --remove-source
```

La captura abre los ejemplos en el servidor local y usa el editor real. Revisa las cuatro imágenes en `site/assets` y prueba la ampliación en la página. Detén el servidor con Ctrl+C al terminar.

## Revisar el sitio

Abre `site/index.html` en el navegador o sirve la carpeta con

```sh
python3 -m http.server 8765 --directory site
```

Visita `http://127.0.0.1:8765`. Comprueba navegación, galería, enlaces de descarga y comandos de instalación. Para publicar, revisa los cambios y utiliza el flujo de publicación autorizado del proyecto.
