"""Tarjetas de selección y acciones para perfiles de comportamiento."""
from functools import partial

from nicegui import ui
from video_studio.prompt_profiles import defaults

ICONS = {
    "demo-corta": "bolt", "demo-larga": "view_list", "formacion": "school",
    "reunion": "groups", "imagenes": "collections", "grabacion": "summarize", "guia": "checklist",
}


def render_cards(profiles, selected, choose, copy, edit, export, restore, builtin_ids):
    """Dibuja el mismo catálogo en el centro y en la preparación."""
    bundled = defaults()
    with ui.element("div").classes("grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3 w-full"):
        for key, profile in profiles.items():
            current = key == selected
            classes = "w-full gap-2 p-3 " + ("border-2 border-blue-500" if current else "border border-gray-600")
            with ui.card().classes(classes):
                with ui.row().classes("items-center w-full gap-2"):
                    ui.icon(ICONS.get(key, "auto_awesome"), size="sm").classes("text-blue-400")
                    title = ui.label(profile["title"]).classes("text-lg font-semibold")
                    if key not in bundled or profile["title"] != bundled[key]["title"]:
                        title.props("data-vs-user")
                    if current:
                        ui.badge("Seleccionado", color="blue")
                ui.label("Imágenes y guion" if profile["mode"] == "images" else "Grabación de sesión").classes("text-xs text-gray-400")
                ui.label(profile["instructions"]).classes("text-sm whitespace-pre-wrap line-clamp-4").props("data-vs-user")
                ui.button("Elegir", icon="check", on_click=partial(choose, key)).props(
                    "outline" if not current else "unelevated")
                with ui.row().classes("items-center gap-1"):
                    ui.button("Copiar", icon="content_copy", on_click=partial(copy, key)).props("flat dense")
                    ui.button("Editar", icon="edit", on_click=partial(edit, key)).props("flat dense")
                    ui.button(icon="file_download", on_click=partial(export, key)).props(
                        'flat dense aria-label="Exportar perfil"').tooltip("Exportar perfil")
                    if key in builtin_ids:
                        ui.button(icon="restore", on_click=partial(restore, key)).props(
                            'flat dense aria-label="Restaurar original"').tooltip("Restaurar original")
