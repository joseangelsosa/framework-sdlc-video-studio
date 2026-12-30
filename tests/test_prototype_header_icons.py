"""Contrato estático de los botones de cabecera del prototipo."""
from html.parser import HTMLParser
from pathlib import Path
import unittest

PROTOTYPE = Path(__file__).resolve().parents[1] / "prototypes/ux-modernization"


class HeaderButtons(HTMLParser):
    def __init__(self):
        super().__init__()
        self.buttons = []
        self.current = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "button" and "header-action" in attrs.get("class", "").split():
            self.current = {"attrs": attrs, "icons": []}
            self.buttons.append(self.current)
        elif tag == "use" and self.current is not None:
            self.current["icons"].append(attrs.get("href"))

    def handle_endtag(self, tag):
        if tag == "button":
            self.current = None


class HeaderIconTests(unittest.TestCase):
    def setUp(self):
        parser = HeaderButtons()
        parser.feed((PROTOTYPE / "index.html").read_text(encoding="utf-8"))
        self.buttons = parser.buttons
        self.css = (PROTOTYPE / "studio.css").read_text(encoding="utf-8")

    def test_actions_have_icons_and_accessible_names(self):
        expected = {
            "settings": "Configuración de aplicación", "language": "Idioma",
            "help": "Ayuda", "about": "Información", "coverage": "Guía de controles",
        }
        panels = {b["attrs"]["data-panel"]: b for b in self.buttons if "data-panel" in b["attrs"]}
        self.assertEqual(set(panels), set(expected))
        for panel, label in expected.items():
            self.assertEqual(panels[panel]["attrs"]["aria-label"], label)
            self.assertEqual(panels[panel]["attrs"]["data-tooltip"], label)
            self.assertEqual(len(panels[panel]["icons"]), 1)

    def test_shared_size_and_keyboard_help(self):
        self.assertEqual(len(self.buttons), 6)
        theme = next(b for b in self.buttons if b["attrs"].get("id") == "theme")
        self.assertEqual(theme["attrs"]["aria-label"], theme["attrs"]["data-tooltip"])
        self.assertIn("width:36px;height:36px", self.css)
        self.assertIn(".header-action:focus-visible", self.css)
        self.assertIn(".header-action:focus-visible::after", self.css)
        self.assertIn("content:attr(data-tooltip)", self.css)
