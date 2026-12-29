"""Compatibilidad de voces por idioma y colores RGB de fundido."""
from pathlib import Path
from dataclasses import asdict
import shutil
import subprocess
import tempfile
import unittest

from video_studio import app_settings, narration
from video_studio.fade_colors import ffmpeg_color, picker_color, stored_color, valid_color
from video_studio.project import Project, Scene
from video_studio.render import edge_fades, render_timeline
from video_studio.timeline import Clip
from test_render_integration import png


class ProjectControlsTests(unittest.TestCase):
    def test_project_voice_schema_and_new_project_defaults(self):
        project = Project("Anterior", narration_defaults={"language": "es", "voice": "em_alex", "speed": 1.2})
        self.assertEqual(Project.from_data(asdict(project)).narration_defaults, project.narration_defaults)
        for invalid in ({"language": "auto", "voices": None},
                        {"language": "auto", "voices": {"es": {}}},
                        {"language": "auto", "english_variant": "fr"}):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                Project.from_data({**asdict(project), "narration_defaults": invalid})
        prefs = app_settings.read_default("settings.json")
        prefs["new_project"].update(start_color="#123456", end_color="#654321")
        defaults = narration.voice_preferences()
        defaults["voices"]["es"] = {"voice": "em_alex", "speed": 1.2}
        prefs["new_project"]["narration_defaults"] = narration.make_voice_defaults("auto", None, None, defaults)
        new = Project("Nuevo")
        app_settings.new_project(new, prefs)
        self.assertEqual((new.start_color, new.end_color), ("#123456", "#654321"))
        self.assertEqual(new.narration_defaults["voices"]["es"]["voice"], "em_alex")
        self.assertEqual((project.start_color, project.end_color), ("black", "black"))
        imported = Project("Sesión", narration_defaults={"language": "en-US", "voice": "af_heart", "speed": 1})
        app_settings.new_project(imported, prefs)
        self.assertEqual(imported.narration_defaults["language"], "en-US")

    def test_automatic_voices_and_block_priority(self):
        defaults = narration.voice_preferences()
        defaults["english_variant"] = "en-GB"
        defaults["voices"]["es"] = {"voice": "em_alex", "speed": 1.1}
        defaults["voices"]["en-GB"] = {"voice": "bm_george", "speed": 1.2}
        saved = narration.make_voice_defaults("auto", None, None, defaults)
        self.assertTrue(narration.valid_voice_defaults(saved))
        es = Scene(script="El vídeo está en la pantalla y es para el usuario")
        en = Scene(script="The video is on the screen and it is for the user")
        self.assertEqual(narration.voice_config(es, saved), ("es", "em_alex", 1.1))
        self.assertEqual(narration.voice_config(en, saved), ("en-GB", "bm_george", 1.2))
        en.voice_settings = {"language": "en-US", "voice": "am_michael", "speed": 0.8}
        self.assertEqual(narration.voice_config(en, saved), ("en-US", "am_michael", 0.8))
        en.voice_settings = {"inherit": True}
        self.assertEqual(narration.voice_config(en, saved), ("en-GB", "bm_george", 1.2))
        self.assertEqual(narration.voice_config(es, {"language": "en-GB", "voice": "bf_emma", "speed": 1}),
                         ("en-GB", "bf_emma", 1))
        saved["voices"]["es"]["voice"] = "invalid"
        self.assertFalse(narration.valid_voice_defaults(saved))

    def test_colors_round_trip_and_reject_invalid_values(self):
        self.assertEqual(picker_color("black"), "#000000")
        self.assertEqual(stored_color("#FFFFFF"), "white")
        self.assertEqual(ffmpeg_color("#12AB34"), "0x12ab34")
        for value in ("red", "#123", "#123456;null", None):
            self.assertFalse(valid_color(value))
            with self.assertRaises(ValueError):
                stored_color(value)
        with tempfile.TemporaryDirectory() as folder:
            project = Project("Colores", start_color="#12ab34", end_color="#3456ef")
            project.save(folder)
            loaded = Project.load(folder)
            self.assertEqual((loaded.start_color, loaded.end_color), ("#12ab34", "#3456ef"))
            self.assertIn("color=0x12ab34", edge_fades(loaded, 60))
            self.assertIn("color=0x3456ef", edge_fades(loaded, 60))
            prefs = app_settings.read_default("settings.json")
            prefs["new_project"]["start_color"] = "#12ab34"
            app_settings.validate_settings(prefs)
            prefs["new_project"]["end_color"] = "red"
            with self.assertRaises(ValueError):
                app_settings.validate_settings(prefs)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg no disponible")
    def test_rgb_fades_in_render(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            project = Project("Fundidos", clips=[], start_color="#00ff00", end_color="#0000ff")
            scene = project.add_scene()
            scene.script = "Rojo"
            scene.image = "red.png"
            png(root / scene.image, (255, 0, 0))
            project.clips.append(Clip("clip", scene.id, "image", 0, 60))
            output = render_timeline(project, root, root / "output.mp4", preview=True)
            raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(output), "-vf",
                                           "crop=2:2,scale=1:1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
            pixels = [tuple(raw[i:i + 3]) for i in range(0, len(raw), 3)]
            self.assertGreater(pixels[0][1], 200)
            self.assertLess(max(pixels[0][0], pixels[0][2]), 50)
            self.assertGreater(pixels[-1][2], 200)
            self.assertLess(max(pixels[-1][0], pixels[-1][1]), 50)
