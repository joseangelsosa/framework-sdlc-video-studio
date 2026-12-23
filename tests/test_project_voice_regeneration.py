from dataclasses import asdict
import hashlib
from pathlib import Path
import tempfile
import unittest

from video_studio.narration import live_narration_scenes, narration_status, project_voice_scenes, voice_config
from video_studio.edit_history import EditHistory
from video_studio.project import Project, Scene, validate
from video_studio.subtitles import Cue, retime_cues, validate_cues
from video_studio.timeline import Clip, delete_clips, live_scene_ids, resize_automatic
from test_render_integration import png


class ProjectVoiceRegenerationTests(unittest.TestCase):
    def test_deleted_blocks_and_voice_clips_are_not_live_and_undo_restores_them(self):
        scenes = [Scene(id=key, script="Texto", audio=key + ".wav", narration={"voice": "ef_dora"})
                  for key in "ABC"]
        project = Project("Voz", scenes=scenes, clips=[
            Clip("a", "A", "audio", 0, 30), Clip("ai", "A", "image", 0, 30),
            Clip("b", "B", "audio", 30, 60), Clip("bi", "B", "image", 30, 60),
            Clip("c", "C", "audio", 60, 90)])
        history = EditHistory()
        history.reset(project)
        self.assertTrue(delete_clips(project, ["a", "b", "bi"]))
        history.record(project, "Eliminar")
        self.assertEqual(live_scene_ids(project), {"A", "C"})
        self.assertEqual([s.id for s in project_voice_scenes(project)], ["C"])
        self.assertFalse(resize_automatic(project, "B", 50))
        self.assertTrue(history.undo(project))
        self.assertEqual([s.id for s in project_voice_scenes(project)], ["A", "B", "C"])
        self.assertTrue(history.redo(project))
        self.assertEqual([s.id for s in live_narration_scenes(project)], ["C"])

    def test_pending_and_split_voice_require_a_live_clip(self):
        scenes = [Scene(id="A", script="Pendiente"), Scene(id="B", script="Sin pista"),
                  Scene(id="C", script="Dividida", audio="c.wav", narration={"voice": "ef_dora"})]
        project = Project("Voz", scenes=scenes, clips=[
            Clip("a", "A", "audio", 0, 30), Clip("bi", "B", "image", 0, 30),
            Clip("c1", "C", "audio", 30, 45), Clip("c2", "C", "audio", 45, 60)])
        self.assertEqual([s.id for s in project_voice_scenes(project)], ["A", "C"])
        project.clips = []
        self.assertEqual(project_voice_scenes(project), [])
        project.clips = None
        self.assertEqual([s.id for s in project_voice_scenes(project)], ["A", "B", "C"])

    def test_select_all_kokoro_and_pending_with_effective_voices(self):
        inherited = Scene(id="A", script="Una", audio="a.wav", narration={"voice": "ef_dora"})
        explicit = Scene(id="B", script="Dos", audio="b.wav", narration={"voice": "ef_dora"},
                         voice_settings={"language": "es", "voice": "ef_dora", "speed": .9})
        pending = Scene(id="C", script="Tres")
        imported = Scene(id="D", script="Cuatro", audio="d.wav", narration={"imported": True})
        previous_kokoro = Scene(id="E", script="Cinco", audio="e.wav", narration={"text_sha256": "hash"})
        visual = Scene(id="F", visual_only=True, script="")
        project = Project("Voz", scenes=[inherited, explicit, pending, imported, previous_kokoro, visual],
                          narration_defaults={"language": "es", "voice": "em_alex", "speed": 1})
        selected = project_voice_scenes(project)
        self.assertEqual([s.id for s in selected], ["A", "B", "C", "E"])
        self.assertEqual([voice_config(s, project.narration_defaults)[1] for s in selected],
                         ["em_alex", "ef_dora", "em_alex", "em_alex"])

    def test_retime_manual_text_gaps_and_equal_duration(self):
        original = [asdict(Cue(10, 30, "Texto editado")), asdict(Cue(45, 90, "Otro texto"))]
        self.assertEqual(retime_cues(original, 100, 100), original)
        adjusted = retime_cues(original, 100, 80)
        self.assertEqual(adjusted, [asdict(Cue(8, 24, "Texto editado")), asdict(Cue(36, 72, "Otro texto"))])
        validate_cues([Cue(**item) for item in retime_cues(original, 100, 2)], 2)
        self.assertIsNone(retime_cues(None, 100, 20))
        self.assertEqual(retime_cues([], 100, 20), [])
        with self.assertRaisesRegex(ValueError, "demasiado corta"):
            retime_cues(original, 100, 1)

    def test_auto_voice_change_marks_old_synthesis_for_retry(self):
        scene = Scene(id="A", script="La historia", audio="voice.wav", image="image.png",
                      narration={"language": "es", "voice": "em_alex", "speed": 1,
                                 "text_sha256": hashlib.sha256("La historia".encode()).hexdigest()})
        project = Project("Voz", scenes=[scene], clips=[Clip("voice", "A", "audio", 0, 60),
                                                          Clip("image", "A", "image", 0, 60)],
                          narration_defaults={"language": "es", "voice": "em_alex", "speed": 1})
        self.assertEqual(narration_status(scene, project.narration_defaults), "Lista")
        project.narration_defaults = {}
        self.assertEqual(narration_status(scene, project.narration_defaults), "Desactualizada")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            png(root / scene.image, (60, 110, 180))
            (root / scene.audio).write_bytes(b"audio")
            self.assertTrue(any("voz de la narración está desactualizada" in error for error in validate(project, root)))
            scene.narration.update(language="es", voice="ef_dora", speed=.9)
            self.assertEqual(validate(project, root), [])
