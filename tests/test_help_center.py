from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from video_studio.help_center import create_help_center, search_topics, topics, validate_topics


class Element:
    def __init__(self, kind, label="", **kwargs):
        self.kind, self.label, self.options = kind, label, kwargs
        self.value = kwargs.get("value", "")

    def classes(self, *args):
        return self

    def props(self, *args):
        return self

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def open(self):
        self.options["opened"] = True

    def close(self):
        self.options["opened"] = False

    def refresh(self):
        self()


class FakeUI:
    def __init__(self):
        self.elements = []

    def element(self, kind, label="", **kwargs):
        item = Element(kind, label, **kwargs)
        self.elements.append(item)
        return item

    def dialog(self):
        return self.element("dialog")

    def card(self):
        return self.element("card")

    def row(self):
        return self.element("row")

    def column(self):
        return self.element("column")

    def button(self, label="", **kwargs):
        return self.element("button", label, **kwargs)

    def label(self, label):
        return self.element("label", label)

    def markdown(self, label):
        return self.element("markdown", label)

    def input(self, label, **kwargs):
        return self.element("input", label, **kwargs)

    def refreshable(self, function):
        def render():
            function()
        render.refresh = render
        return render

    def latest(self, kind, label):
        return next(item for item in reversed(self.elements) if item.kind == kind and item.label == label)


class HelpCenterTests(unittest.TestCase):
    def test_editing_gestures_have_examples_and_cross_links(self):
        by_id = {item["id"]: item for item in topics()}
        self.assertIn("Shift", by_id["multi-selection"]["body"])
        self.assertIn("rectángulo", by_id["multi-selection"]["body"])
        self.assertIn("frontera", by_id["magnetic-connections"]["body"].lower())
        self.assertIn("imagen y voz", by_id["magnetic-connections"]["body"].lower())
        self.assertIn("magnetic-connections", by_id["links"]["related"])

    def test_functional_changes_require_help_maintenance(self):
        root = Path(__file__).resolve().parents[1]
        instructions = (root / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("En cada cambio funcional actualiza los temas afectados", instructions)
        self.assertIn("video_studio/help_topics.json", instructions)
        self.assertTrue((root / "docs/AYUDA-MANTENIMIENTO.md").is_file())

    def test_catalog_covers_editor_and_all_related_topics_exist(self):
        items = topics()
        validate_topics(items)
        ids = {item["id"] for item in items}
        self.assertTrue({"guided-project", "projects", "local-tools", "blocks", "timeline", "links",
                         "curtains", "narration", "voices", "subtitles", "music", "range", "fades",
                         "export", "history", "appearance"} <= ids)

    def test_search_ignores_accents_and_matches_all_words(self):
        self.assertIn("narration", {item["id"] for item in search_topics("GENERAR narracion")})
        self.assertEqual(search_topics("palabraimposible"), [])
        self.assertEqual(search_topics(""), topics())

    def test_invalid_catalog_and_links_are_rejected(self):
        for mutation in (lambda items: items.append(deepcopy(items[0])),
                         lambda items: items[0].update(related=["missing"]),
                         lambda items: items[0].update(body=""),
                         lambda items: items[0].update(id="Bad ID")):
            items = deepcopy(topics())
            mutation(items)
            with self.assertRaises(ValueError):
                validate_topics(items)

    def test_navigation_search_and_contextual_open(self):
        ui = FakeUI()
        with patch.dict("sys.modules", {"nicegui": SimpleNamespace(ui=ui)}), \
                patch("video_studio.app_settings.language_catalog", return_value={"help": {}}):
            open_help = create_help_center()
        open_help()
        self.assertTrue(ui.latest("dialog", "").options["opened"])
        self.assertIsNotNone(ui.latest("label", "Índice de ayuda"))
        ui.latest("input", "Buscar en la ayuda").options["on_change"](SimpleNamespace(value="subtítulos"))
        ui.latest("button", "Subtítulos y estilo").options["on_click"]()
        self.assertIsNotNone(ui.latest("markdown", next(item["body"] for item in topics() if item["id"] == "subtitles")))
        ui.latest("button", "Volver al índice").options["on_click"]()
        self.assertIsNotNone(ui.latest("label", "Índice de ayuda"))
        open_help("music")
        self.assertIsNotNone(ui.latest("label", "Música de fondo y niveles"))
        open_help("unknown")
        self.assertIsNotNone(ui.latest("label", "Índice de ayuda"))
