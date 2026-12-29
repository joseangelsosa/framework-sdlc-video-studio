from html.parser import HTMLParser
import json
from pathlib import Path
import tempfile
import unittest

from video_studio.edit_history import EditHistory
from video_studio.editor_controls import set_track_volume, zoom_scale
from video_studio.project import Project
from video_studio.timeline import append_scene, Clip
from video_studio.operation_catalog import describe
from video_studio.timeline_view import STYLE_AND_SCRIPT, TRACK_HEADER_WIDTH, timeline_html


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
                         ["image_upload", "video_audio_toggle", "video_audio_volume", "voice_volume", "subtitles_toggle", "subtitles", "music_toggle", "music_volume", "music"])
        for action in parser.actions:
            self.assertEqual(action["aria-label"], action["data-tip"])
        self.assertEqual([a["style"] for a in parser.actions],
                         [f"grid-column:{n}" for n in (3, 2, 3, 3, 2, 3, 1, 2, 3)])
        self.assertIn(f'data-header-width="{TRACK_HEADER_WIDTH}"', html)
        self.assertIn('class="vs-track-name"', html)
        self.assertIn('class="vs-track-actions"', html)
        self.assertIn(f"margin-left:{TRACK_HEADER_WIDTH}px", STYLE_AND_SCRIPT)
        self.assertNotIn('type="range"', html)
        self.assertLess(html.index('data-action="music"'), html.index('class="vs-track"', html.index('data-action="music"')))
        self.assertIn("position:sticky", STYLE_AND_SCRIPT)
        empty = Buttons()
        empty.feed(timeline_html(Project("", clips=[]), None, controls=False))
        self.assertEqual(empty.actions, [])

    def test_track_activation_icons_and_history(self):
        project = Project("Prueba", clips=[Clip("music", "", "music", 0, 60)],
                          music={"file": "music.wav"}, music_volume=.35)
        html = timeline_html(project, None)
        self.assertIn('data-tip="Desactivar subtítulos"', html)
        self.assertIn('data-tip="Desactivar música"', html)
        history = EditHistory()
        history.reset(project)
        project.music_enabled = False
        entry = describe("music_toggle", project)
        history.record(project, entry.text, entry.icon)
        self.assertIn("Desactivada", entry.text)
        html = timeline_html(project, None)
        self.assertIn('data-tip="Activar música"', html)
        self.assertIn('class="vs-clip music off"', html)
        self.assertIn('data-tip="Desactivar subtítulos"', html)
        self.assertEqual(project.music_volume, .35)
        self.assertTrue(history.undo(project))
        self.assertTrue(project.music_enabled)
        self.assertTrue(history.redo(project))
        self.assertFalse(project.music_enabled)
        self.assertEqual((project.clips[0].start, project.clips[0].end), (0, 60))

    def test_music_activation_persistence_and_legacy_default(self):
        self.assertTrue(Project("Nuevo").music_enabled)
        project = Project("Guardado", music_enabled=False)
        with tempfile.TemporaryDirectory() as directory:
            project.save(directory)
            self.assertFalse(Project.load(directory).music_enabled)
            path = Path(directory) / "project.json"
            data = json.loads(path.read_text())
            del data["music_enabled"]
            path.write_text(json.dumps(data))
            self.assertTrue(Project.load(directory).music_enabled)
            data["music_enabled"] = "no"
            path.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                Project.load(directory)

    def test_volume_save_undo_and_independence(self):
        project = Project("Prueba")
        history = EditHistory()
        history.reset(project)
        self.assertTrue(set_track_volume(project, "voice_volume", 45))
        self.assertEqual(project.music_volume, .2)
        history.record(project, "Voz")
        self.assertFalse(set_track_volume(project, "voice_volume", 45))
        self.assertTrue(set_track_volume(project, "music_volume", 0))
        self.assertTrue(set_track_volume(project, "video_volume", 37))
        self.assertEqual(project.video_volume, .37)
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
        self.assertEqual(zoom_scale(1, "out"), 1)
        self.assertEqual(zoom_scale(2, "out"), 1)
        self.assertEqual(zoom_scale(160, "in"), 160)
        self.assertEqual(zoom_scale(70, "in"), 140)
        self.assertEqual(zoom_scale(70, "out"), 35)
        with self.assertRaises(ValueError):
            zoom_scale(70, "other")

    def test_header_and_actions_are_wired(self):
        source = (Path(__file__).resolve().parents[1] / "video_studio/ui.py").read_text()
        for text in ('ui.label("Nuevo proyecto")', 'ui.label("Proyecto")', 'ui.label("Vista previa")',
                     'panel_button("create_ai"', 'panel_button("create_images"', 'panel_button("create_manual"', 'choose_project(lambda: ui.timer(0.01, create_video_project, once=True))',
                     '.set_enabled(bool(project))', '"Añadir bloque").set_enabled(bool(project))', '"Reintentar narraciones pendientes"',
                     'icon="zoom_in"', 'icon="zoom_out"', 'ui.on("vs_track_action", track_action)'):
            self.assertIn(text, source)
        self.assertNotIn("ui.slider(min=15", source)
