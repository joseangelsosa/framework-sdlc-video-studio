"""Actualiza el inventario de requisitos y cambios de Video Studio."""
from pathlib import Path
import re
from html import escape

ROOT = Path(__file__).resolve().parents[1]


def link(path, label):
    return f"[{label}](../{path.relative_to(ROOT).as_posix()})"


def main():
    lines = ["# Inventario de producto y SDLC", "",
             "Generado con `python3 tools/build_product_inventory.py`. "
             "Las especificaciones vigentes describen el contrato registrado. "
             "Los cambios archivados conservan su contexto histórico. Un resumen SDLC "
             "puede documentar una propuesta, un prototipo o una candidata pendiente.", "",
             "## Especificaciones vigentes", ""]
    specs = sorted((ROOT / "openspec/specs").glob("*/spec.md"))
    public_sections = []
    for path in specs:
        text = path.read_text(encoding="utf-8")
        requirements = re.findall(r"^### Requirement: (.+)$", text, re.M)
        scenarios = re.findall(r"^#### Scenario: (.+)$", text, re.M)
        public_sections.append(
            "<details><summary>" + escape(path.parent.name) + " · " +
            str(len(requirements)) + " requisitos</summary><ul>" +
            "".join("<li>" + escape(r) + "</li>" for r in requirements) +
            "</ul><p>Escenarios</p><ul>" +
            "".join("<li>" + escape(r) + "</li>" for r in scenarios) +
            "</ul></details>"
        )
        lines += [f"### {link(path, path.parent.name)}", "",
                  f"{len(requirements)} requisitos y {len(scenarios)} escenarios.", "",
                  "Requisitos", *[f"- {r}" for r in requirements], "",
                  "Escenarios", *[f"- {s}" for s in scenarios], ""]
    changes = {}
    base = ROOT / "openspec/changes"
    for path in sorted(base.glob("*/proposal.md")):
        changes[path.parent.name] = (path, "activo")
    for path in sorted((base / "archive").glob("*/proposal.md")):
        name = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", path.parent.name)
        changes[name] = (path, "archivado")
    summaries = {p.parent.name: p for p in (ROOT / ".sdlc/changes").glob("*/resumen.md")}
    lines += ["## Cambios y evidencias", "",
              "El estado indica la ubicación de OpenSpec. Consulta cada resumen para conocer "
              "las comprobaciones, decisiones y aceptación registradas.", "",
              "| Cambio | OpenSpec | Registro SDLC |", "| --- | --- | --- |"]
    for name in sorted(set(changes) | set(summaries)):
        spec = changes.get(name)
        summary = summaries.get(name)
        lines.append(f"| {name} | {link(spec[0], spec[1]) if spec else 'Sin propuesta localizada'} | "
                     f"{link(summary, 'Resumen') if summary else 'Sin resumen localizado'} |")
    lines += ["", f"Total de especificaciones vigentes: {len(specs)}. "
              f"Cambios OpenSpec: {len(changes)}. Resúmenes SDLC: {len(summaries)}.", ""]
    (ROOT / "docs/INVENTARIO-SDLC.md").write_text("\n".join(lines), encoding="utf-8")
    change_items = []
    for name in sorted(set(changes) | set(summaries)):
        state = changes[name][1] if name in changes else "sin propuesta localizada"
        change_items.append("<li>" + escape(name) + " · " + escape(state) + "</li>")
    public = """<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Inventario SDLC · Video Studio</title><link rel="stylesheet" href="style.css"></head>
<body><header class="top"><a class="brand" href="index.html"><span class="mark" aria-hidden="true"><i></i><i></i><i></i></span> Video Studio</a>
<nav aria-label="Navegación principal"><a href="index.html">Producto</a><a href="bitacora.html">Bitácora</a></nav></header>
<main class="prose"><p class="eyebrow">PRODUCTO / TRAZABILIDAD</p><h1>Inventario SDLC</h1>
<p>Requisitos y escenarios vigentes, junto al estado registrado de los cambios. Los cambios históricos pueden corresponder a prototipos o propuestas sustituidas.</p>
<h2>Especificaciones vigentes</h2>""" + "".join(public_sections) +         "<h2>Cambios registrados</h2><ul>" + "".join(change_items) +         '</ul><p><a href="bitacora.html">Volver a la bitácora</a></p></main></body></html>\n'
    (ROOT / "site/inventario.html").write_text(public, encoding="utf-8")


if __name__ == "__main__":
    main()
