"""Geometría de conexiones y posición de controles del editor."""
from html.parser import HTMLParser
import json
from pathlib import Path
import shutil
import subprocess
import unittest

from video_studio.project import Project
from video_studio.timeline import Clip, editor_clips
from video_studio.timeline_view import STYLE_AND_SCRIPT, link_geometry, timeline_html, timeline_links

ROOT = Path(__file__).resolve().parents[1]


class Elements(HTMLParser):
    def __init__(self, markup):
        super().__init__()
        self.elements = []
        self.feed(markup)

    def handle_starttag(self, tag, attrs):
        self.elements.append((tag, dict(attrs)))


class TimelineLinkGeometryTests(unittest.TestCase):
    def setUp(self):
        self.project = Project("Prueba", clips=[])
        scene = self.project.add_scene()
        scene.audio, scene.script = "voice.wav", "Una frase."
        self.project.clips = [Clip("image", scene.id, "image", 0, 120),
                              Clip("voice", scene.id, "audio", 30, 120)]
        self.scene = scene

    def test_connections_identify_endpoints_and_states(self):
        p = self.project
        self.scene.linked = False
        p.clips[1].subtitle_linked = True
        pairs = list(timeline_links(editor_clips(p), {self.scene.id: self.scene}, {self.scene.id}))
        self.assertEqual([(a.id, b.id, kind, linked) for a, b, kind, linked, *_ in pairs],
                         [("image", "voice", "image", False), ("voice", "subtitle:voice", "subtitle", True)])
        elements = Elements(timeline_html(p, None)).elements
        buttons = [a for tag, a in elements if tag == "button" and "vs-link" in a.get("class", "").split()]
        self.assertEqual([(a["data-source"], a["data-target"], a["aria-pressed"]) for a in buttons],
                         [("image", "voice", "false"), ("voice", "subtitle:voice", "true")])
        self.assertEqual(len([1 for tag, a in elements if tag == "svg" and "vs-pair-line" in a.get("class", "")]), 2)

    def test_split_visuals_and_missing_audio(self):
        p = self.project
        p.clips.append(Clip("image2", self.scene.id, "image", 120, 180))
        pairs = list(timeline_links(editor_clips(p), {self.scene.id: self.scene}, {self.scene.id}))
        self.assertEqual({a.id for a, _, kind, *_ in pairs if kind == "image"}, {"image", "image2"})
        self.assertEqual(list(timeline_links(p.clips[:1], {self.scene.id: self.scene}, set())), [])

    @unittest.skipUnless(shutil.which("node"), "Node no disponible")
    def test_drag_geometry_matches_initial_render(self):
        script = STYLE_AND_SCRIPT.split(" function pairGeometry(", 1)[1].split(" function draw(", 1)[0]
        script = "function pairGeometry(" + script
        for scale in (1, 70, 180):
            for start in (0, 30, 240):
                a = Clip("a", "s", "image", 10, 100)
                b = Clip("b", "s", "audio", start, start + 35)
                expected = link_geometry(a, b, 72, 156, scale)
                data = {"a": {"start": a.start, "end": a.end}, "b": {"start": b.start, "end": b.end}}
                code = script + "\nconst d=" + json.dumps(data) + f"; console.log(JSON.stringify(pairGeometry(d.a,d.b,72,156,{scale / 30})));"
                actual = json.loads(subprocess.check_output(["node", "-e", code], text=True))
                for key, value in (("left", expected[0]), ("width", expected[2]), ("height", expected[3]),
                                   ("x1", expected[5]), ("x2", expected[6]), ("button", expected[7] - 10)):
                    self.assertAlmostEqual(actual[key], value)

    def test_export_is_on_right_of_transport(self):
        self.assertIn(".vs-transport {display:flex; grid-column:1; grid-row:3", STYLE_AND_SCRIPT)
        self.assertIn(".vs-output-actions {display:flex; grid-column:2; grid-row:3", STYLE_AND_SCRIPT)
        source = (ROOT / "video_studio/ui.py").read_text()
        self.assertIn('ui.button("Exportar", icon="file_download", on_click=export_dialog)', source)
