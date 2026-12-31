"""Entrada única y navegación de la cabecera."""
from html.parser import HTMLParser
from pathlib import Path
import unittest
from unittest.mock import patch

from video_studio import ui


class HeaderParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.buttons = []
        self.summaries = []

    def handle_starttag(self, tag, attrs):
        if tag == "button":
            self.buttons.append(dict(attrs))

    def handle_data(self, data):
        if data.strip():
            self.summaries.append(data.strip())


class EditorEntryTests(unittest.TestCase):
    def test_main_starts_connected_editor(self):
        with patch("video_studio.web_editor.app.main") as main:
            ui.main()
            main.assert_called_once_with()

    def test_header_has_direct_open_and_project_icons(self):
        html = (Path(__file__).resolve().parents[1] / "video_studio/web_editor/index.html").read_text()
        header = html.split('<header class="topbar">', 1)[1].split('</header>', 1)[0]
        self.assertIn('<summary>Nuevo</summary>', header)
        self.assertNotIn('<summary>Proyecto</summary>', header)
        self.assertIn('data-panel="open">Abrir</button>', header)
        new_menu = header.split('<summary>Nuevo</summary>', 1)[1].split('</details>', 1)[0]
        self.assertNotIn('data-panel="open"', new_menu)
        parser = HeaderParser()
        parser.feed(header)
        actions = {b["data-panel"] for b in parser.buttons if "data-project-action" in b}
        self.assertEqual(actions, {"title", "save", "voice", "pronunciation", "fades",
                                   "subtitles", "music", "volumes"})
        for button in parser.buttons:
            if "data-project-action" in button:
                self.assertTrue(button.get("aria-label"))
