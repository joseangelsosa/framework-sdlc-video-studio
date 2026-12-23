import hashlib
import tempfile
import unittest

from video_studio.narration import detect_language, narration_status, voice_config
from video_studio.project import Project, Scene
from video_studio.timeline import append_scene
from video_studio.timeline_view import timeline_html


class GuidedEditorTests(unittest.TestCase):
    def test_language_and_manual_voice(self):
        self.assertEqual(detect_language("La historia de los barcos en el mar."), "es")
        self.assertEqual(detect_language("The story of the ships in the sea."), "en-US")
        self.assertEqual(detect_language("123"), "es")
        scene = Scene(script="The story of the ships in the sea.")
        self.assertEqual(voice_config(scene), ("en-US", "af_heart", 1.0))
        scene.voice_settings = {"language": "en-GB", "voice": "bm_george", "speed": 1.1}
        project = Project("Voces", scenes=[scene])
        with tempfile.TemporaryDirectory() as root:
            project.save(root)
            restored = Project.load(root).scenes[0]
            self.assertEqual(voice_config(restored), ("en-GB", "bm_george", 1.1))

    def test_status_changes(self):
        scene = Scene(script="Hola")
        self.assertEqual(narration_status(scene), "Pendiente")
        scene.audio = "audio.wav"
        scene.narration = {"text_sha256": hashlib.sha256(b"Hola").hexdigest(),
                           "language": "es", "voice": "ef_dora", "speed": 0.9}
        self.assertEqual(narration_status(scene), "Lista")
        scene.voice_settings = {"language": "es", "voice": "em_alex", "speed": 0.9}
        self.assertEqual(narration_status(scene), "Desactualizada")
        scene.narration["voice"] = "em_alex"
        self.assertEqual(narration_status(scene), "Lista")
        scene.voice_settings = {"automatic": True}
        self.assertEqual(narration_status(scene), "Desactualizada")
        scene.voice_settings = {}
        scene.script = "Adiós"
        self.assertEqual(narration_status(scene), "Desactualizada")

    def test_zoom_and_pending_audio(self):
        project = Project("Pistas", clips=[])
        scene = project.add_scene()
        append_scene(project, scene)
        small = timeline_html(project, scene.id, 20)
        large = timeline_html(project, scene.id, 100)
        self.assertNotIn('class="vs-clip audio', small)
        self.assertIn('data-scale="20"', small)
        self.assertIn('data-scale="100"', large)
        scene.audio = "audio.wav"
        self.assertIn('class="vs-clip audio', timeline_html(project, scene.id, 20))
        self.assertEqual((project.clips[0].start, project.clips[0].end), (0, 150))
