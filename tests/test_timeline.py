import json
from pathlib import Path
import shutil
import tempfile
import unittest
import wave

from video_studio.content import example, export_content, import_content, prompt
from video_studio.project import Project
from video_studio.timeline import append_scene, edit_clip, initialize, resize_automatic, validate_clips
from video_studio.timeline_view import timeline_html
from video_studio.render import probe, render_timeline


class TimelineTests(unittest.TestCase):
    def test_edit_and_persist(self):
        project = Project("Edición", clips=[])
        for _ in range(2):
            append_scene(project, project.add_scene())
        first = project.clips[0]
        edit_clip(project, first.id, 0, 100, 0)
        edit_clip(project, first.id, 0, 160, 0)
        self.assertEqual(first.end, 160)
        self.assertEqual(project.clips[2].start, 160)
        edit_clip(project, first.id, -1, 160, 0)
        self.assertEqual(first.start, 0)
        self.assertFalse(resize_automatic(project, project.scenes[0].id, 60))
        with tempfile.TemporaryDirectory() as root:
            project.save(root)
            reopened = Project.load(root)
            validate_clips(reopened)
            self.assertEqual(reopened.clips[0].end, 160)
            self.assertIn("vs-clip", timeline_html(reopened, reopened.scenes[0].id))

    def test_migration_and_automatic_resize(self):
        with tempfile.TemporaryDirectory() as root:
            old = {"version": 1, "title": "Anterior", "scenes": [
                {"id": "A", "script": "Hola", "image": "", "audio": ""}]}
            (Path(root) / "project.json").write_text(json.dumps(old))
            project = Project.load(root)
            initialize(project, root)
            self.assertEqual(project.clips[0].end, 150)
            self.assertTrue(resize_automatic(project, "A", 60))
            project.save(root)
            self.assertEqual(json.loads((Path(root) / "project.v1.backup.json").read_text()), old)
            self.assertEqual(Project.load(root).clips[1].end, 60)

    def test_contract(self):
        self.assertIn(json.dumps(example(), ensure_ascii=False, indent=2), prompt())
        with tempfile.TemporaryDirectory() as root:
            project = import_content(example(), root, root)
            self.assertEqual(len(project.clips), 6)
            self.assertEqual(project.scenes[1].pending_image, "B001.png")
            self.assertEqual(export_content(project)["blocks"][1]["image"], "B001.png")
            self.assertEqual(import_content(export_content(project), root, root).scenes[1].script,
                             project.scenes[1].script)
            invalid = example()
            invalid["blocks"][1]["id"] = "INICIO"
            with self.assertRaises(ValueError):
                import_content(invalid, root, root)
            invalid = example()
            invalid["blocks"][0]["image"] = "../outside.png"
            with self.assertRaises(ValueError):
                import_content(invalid, root, root)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg no disponible")
    def test_preview_with_gaps(self):
        from test_render_integration import png
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            project = Project("Pistas", clips=[])
            scene = project.add_scene()
            scene.script, scene.image, scene.audio = "Hola", "image.png", "audio.wav"
            png(root / scene.image, (255, 0, 0))
            with wave.open(str(root / scene.audio), "wb") as audio:
                audio.setparams((1, 2, 24000, 0, "NONE", "not compressed"))
                audio.writeframes(b"\0\0" * 12000)
            append_scene(project, scene, 15)
            edit_clip(project, project.clips[0].id, 15, 30, 0)
            project.video_start, project.video_end, project.video_auto = 0, 30, False
            output = render_timeline(project, root, root / "preview.mp4", preview=True)
            streams = probe(output)["streams"]
            video = next(s for s in streams if s["codec_type"] == "video")
            self.assertEqual((video["width"], video["height"]), (480, 270))
            self.assertAlmostEqual(float(video["duration"]), 1, delta=0.1)
            self.assertTrue(any(s["codec_name"] == "aac" for s in streams))
            final = render_timeline(project, root, root / "final.mp4", resolution="360p")
            final_video = next(s for s in probe(final)["streams"] if s["codec_type"] == "video")
            self.assertEqual((final_video["width"], final_video["height"]), (640, 360))
