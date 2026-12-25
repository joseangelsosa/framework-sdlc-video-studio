"""Selección y estado de las fronteras de disolución."""
from html.parser import HTMLParser
from pathlib import Path
import unittest

from video_studio.project import Project
from video_studio.timeline import append_scene
from video_studio.timeline_view import STYLE_AND_SCRIPT, timeline_html
from video_studio.video_clips import dissolve_key, selected_dissolve_boundary, visual_boundaries


class BoundaryParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.boundaries = []

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "button" and "vs-dissolve-boundary" in values.get("class", ""):
            self.boundaries.append(values)


class DissolveControlsTests(unittest.TestCase):
    def setUp(self):
        self.project = Project("Disoluciones", clips=[])
        for _ in range(3):
            append_scene(self.project, self.project.add_scene(), 30)
        self.visuals = [c for c in self.project.clips if c.kind == "image"]

    def test_toolbar_uses_icons_and_accessible_names(self):
        source = (Path(__file__).resolve().parents[1] / "video_studio/ui.py").read_text()
        for icon, label in (("content_cut", "Dividir selección en el cursor (S)"),
                            ("blur_on", "Disolución · activar o desactivar en la frontera"),
                            ("add", "Añadir bloque")):
            self.assertIn(f'ui.button(icon="{icon}"', source)
            self.assertIn(f'"{label}").set_enabled(bool(project))', source)

    def test_toolbar_matches_track_button_dimensions(self):
        self.assertIn(".vs-toolbar .q-btn {width:25px; height:25px;", STYLE_AND_SCRIPT)
        self.assertIn(".vs-toolbar .q-btn .q-icon {font-size:17px !important}", STYLE_AND_SCRIPT)
        source = (Path(__file__).resolve().parents[1] / "video_studio/ui.py").read_text()
        self.assertIn('ui.button(icon="refresh", on_click=lambda: generate_scenes())', source)

    def test_selected_right_takes_priority_over_cursor(self):
        a, b, c = self.visuals
        self.assertEqual(selected_dissolve_boundary(self.project, [c.id], b.start), (b, c))
        self.assertEqual(selected_dissolve_boundary(self.project, [], b.start), (a, b))
        self.assertIsNone(selected_dissolve_boundary(self.project, [a.id], b.start))
        self.assertIsNone(selected_dissolve_boundary(self.project, [b.id, c.id], b.start))
        self.assertIsNone(selected_dissolve_boundary(self.project, [], b.start + 1))

    def test_only_contiguous_visuals_have_controls(self):
        a, b, c = self.visuals
        b.start += 5
        b.end += 5
        self.assertEqual(visual_boundaries(self.project), [])
        parser = BoundaryParser()
        parser.feed(timeline_html(self.project, None))
        self.assertEqual(parser.boundaries, [])

    def test_markers_reflect_saved_preference_and_can_be_hidden(self):
        a, b, c = self.visuals
        self.project.dissolves[dissolve_key(a, b)] = False
        parser = BoundaryParser()
        parser.feed(timeline_html(self.project, None))
        self.assertEqual([x["aria-pressed"] for x in parser.boundaries], ["false", "true"])
        self.assertEqual(parser.boundaries[0]["data-right"], b.id)
        self.assertEqual(parser.boundaries[0]["data-tip"], "Activar disolución")
        hidden = BoundaryParser()
        hidden.feed(timeline_html(self.project, None, controls=False))
        self.assertEqual(hidden.boundaries, [])
