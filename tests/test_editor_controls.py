from html.parser import HTMLParser
from pathlib import Path
import tempfile
import unittest

from video_studio.edit_history import EditHistory
from video_studio.editor_controls import set_track_volume, zoom_scale
from video_studio.project import Project
from video_studio.timeline import append_scene
from video_studio.timeline_view import STYLE_AND_SCRIPT, timeline_html


class Buttons(HTMLParser):
    def __init__(self):
        super().__init__()
        self.actions = []

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "button" and values.get("class") == "vs-track-action":
            self.actions.append(values)


class EditorControlsTests(unittest.TestCase):
    def test_track_actions_have_names_and_descriptions_without_sliders(self):
        project = Project("Prueba", clips=[])
        append_scene(project, project.add_scene())
        html = timeline_html(project, None)
        parser = Buttons()
        parser.feed(html)
        self.assertEqual([a["data-action"] for a in parser.actions],
                         ["image_upload", "voice_volume", "subtitles_toggle", "subtitles", "music_volume", "music"])
        for action in parser.actions:
            self.assertEqual(action["aria-label"], action["data-tip"])
        self.assertNotIn('type="range"', html)
        self.assertLess(html.index('data-action="music"'), html.index('class="vs-track"', html.index('data-action="music"')))
        self.assertIn("position:sticky", STYLE_AND_SCRIPT)
        empty = Buttons()
        empty.feed(timeline_html(Project("", clips=[]), None, controls=False))
        self.assertEqual(empty.actions, [])

    def test_volume_save_undo_and_independence(self):
        project = Project("Prueba")
        history = EditHistory()
        history.reset(project)
        self.assertTrue(set_track_volume(project, "voice_volume", 45))
        self.assertEqual(project.music_volume, .2)
        history.record(project, "Voz")
        self.assertFalse(set_track_volume(project, "voice_volume", 45))
        self.assertTrue(set_track_volume(project, "music_volume", 0))
        history.record(project, "Música")
        self.assertEqual(project.voice_volume, .45)
        with tempfile.TemporaryDirectory() as root:
            project.save(root)
            restored = Project.load(root)
            self.assertEqual((restored.voice_volume, restored.music_volume), (.45, 0))
        history.undo(project)
        self.assertEqual((project.voice_volume, project.music_volume), (.45, .2))
        history.undo(project)
        self.assertEqual((project.voice_volume, project.music_volume), (1, .2))

    def test_volume_rejects_invalid_values_without_mutation(self):
        project = Project("Prueba")
        for attribute, value in (("other", 20), ("voice_volume", -1), ("music_volume", 101),
                                 ("voice_volume", 2.5), ("voice_volume", True)):
            with self.assertRaises(ValueError):
                set_track_volume(project, attribute, value)
        self.assertEqual((project.voice_volume, project.music_volume), (1, .2))

    def test_zoom_limits(self):
        self.assertEqual(zoom_scale(15, "out"), 15)
        self.assertEqual(zoom_scale(160, "in"), 160)
        self.assertEqual(zoom_scale(70, "in"), 140)
        self.assertEqual(zoom_scale(70, "out"), 35)
        with self.assertRaises(ValueError):
            zoom_scale(70, "other")

    def test_header_and_actions_are_wired(self):
        source = (Path(__file__).resolve().parents[1] / "video_studio/ui.py").read_text()
        for text in ('ui.label("Nuevo proyecto")', 'ui.label("Proyecto")', 'ui.label("Vista previa")',
                     'ui.button("Crear vídeo desde imágenes y guion"', 'ui.button("Editar vídeo"', 'props("outline disable")',
                     '.set_enabled(bool(project))', 'ui.button("Añadir bloque"', 'ui.button("Reintentar pendientes"',
                     'icon="zoom_in"', 'icon="zoom_out"', 'ui.on("vs_track_action", track_action)'):
            self.assertIn(text, source)
        self.assertNotIn("ui.slider(min=15", source)
