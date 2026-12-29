"""Catálogo y navegación de la ayuda integrada."""
from functools import lru_cache
import json
from pathlib import Path
import re
import unicodedata


def normalize(text):
    return "".join(char for char in unicodedata.normalize("NFKD", text.casefold())
                   if not unicodedata.combining(char))


@lru_cache(maxsize=1)
def topics():
    return json.loads(Path(__file__).with_name("help_topics.json").read_text(encoding="utf-8"))


def validate_topics(items):
    if not isinstance(items, list) or not items:
        raise ValueError("El catálogo de ayuda está vacío")
    ids = set()
    for item in items:
        if not isinstance(item, dict):
            raise ValueError("Tema de ayuda inválido")
        key = item.get("id")
        if not isinstance(key, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", key) or key in ids:
            raise ValueError("Identificador de ayuda inválido o repetido")
        if any(not isinstance(item.get(field), str) or not item[field].strip()
               for field in ("title", "category", "body")):
            raise ValueError(f"Tema incompleto · {key}")
        related = item.get("related")
        if not isinstance(related, list) or any(not isinstance(value, str) for value in related):
            raise ValueError(f"Enlaces inválidos · {key}")
        ids.add(key)
    for item in items:
        if any(key not in ids or key == item["id"] for key in item["related"]):
            raise ValueError(f"Referencia de ayuda inválida · {item['id']}")


def search_topics(query, items=None):
    items = topics() if items is None else items
    words = normalize(query).split()
    return [item for item in items if all(
        word in normalize(" ".join(item[field] for field in ("title", "category", "body")))
        for word in words)]


def create_help_center(language=lambda: "es"):
    """Devuelve open_help(topic_id=None) para la cabecera y futuros enlaces contextuales."""
    from nicegui import ui

    from video_studio.app_settings import language_catalog, read_default

    def localized():
        try:
            translations = language_catalog(language())["help"]
        except (ValueError, KeyError):
            translations = read_default(f"languages/{language()}.json")["help"]
        return [{**item, **{k: v for k, v in translations.get(item["id"], {}).items()
                            if k in ("title", "category", "body") and isinstance(v, str)}}
                for item in topics()]

    items = localized()
    by_id = {item["id"]: item for item in items}
    state = {"selected": None, "query": ""}

    def select(key=None):
        state["selected"] = key if key in by_id else None
        index.refresh()
        article.refresh()

    def search(event):
        state["query"] = event.value or ""
        index.refresh()

    @ui.refreshable
    def index():
        found = search_topics(state["query"], items)
        if not found:
            ui.label("No hay temas que coincidan. Prueba otra búsqueda.").classes("text-sm")
        categories = dict.fromkeys(item["category"] for item in found)
        for category in categories:
            ui.label(category).classes("text-sm font-bold mt-3")
            for item in found:
                if item["category"] != category:
                    continue
                props = "flat no-caps align=left"
                button = ui.button(item["title"], on_click=lambda key=item["id"]: select(key))
                button.props(props).classes("w-full justify-start text-left")
                if item["id"] == state["selected"]:
                    button.classes("bg-blue-500/20")

    @ui.refreshable
    def article():
        item = by_id.get(state["selected"])
        if not item:
            ui.label("Índice de ayuda").classes("text-xl font-bold")
            ui.label("Selecciona un tema o busca una palabra para consultar las instrucciones.")
            return
        ui.button("Volver al índice", icon="arrow_back", on_click=lambda: select()).props("flat no-caps")
        ui.label(item["category"]).classes("text-sm text-gray-500")
        ui.label(item["title"]).classes("text-xl font-bold")
        ui.markdown(item["body"]).classes("w-full")
        if item["related"]:
            ui.label("Temas relacionados").classes("font-semibold")
            for key in item["related"]:
                ui.button(by_id[key]["title"], on_click=lambda key=key: select(key)).props("flat no-caps align=left")

    with ui.dialog() as dialog, ui.card().classes("w-full max-w-5xl max-h-[90dvh] overflow-y-auto"):
        with ui.row().classes("w-full items-center justify-between"):
            ui.label("Ayuda de Video Studio").classes("text-2xl font-bold")
            ui.button(icon="close", on_click=dialog.close).props('flat round aria-label="Cerrar ayuda"')
        with ui.element("div").classes("grid grid-cols-1 md:grid-cols-[minmax(220px,1fr)_2fr] gap-5 w-full"):
            with ui.column().classes("w-full min-w-0"):
                search_input = ui.input("Buscar en la ayuda", on_change=search).classes("w-full").props("clearable")
                with ui.column().classes("w-full gap-1 md:max-h-[65dvh] overflow-y-auto"):
                    index()
            with ui.column().classes("w-full min-w-0 md:max-h-[70dvh] overflow-y-auto"):
                article()

    def open_help(topic_id=None):
        state["query"] = ""
        search_input.value = ""
        select(topic_id)
        dialog.open()

    def refresh_language():
        items[:] = localized()
        by_id.clear()
        by_id.update({item["id"]: item for item in items})
        index.refresh()
        article.refresh()

    open_help.refresh_language = refresh_language
    return open_help
