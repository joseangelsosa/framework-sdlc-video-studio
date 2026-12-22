import math
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import wave

from video_studio.project import Project
from video_studio.render import audio_duration, render, validate_media


class RenderTests(unittest.TestCase):
    def test_duration_rejects_non_audio_and_invalid_values(self):
        with patch("video_studio.render.probe", return_value={"streams": [{"codec_type": "video"}]}):
            with self.assertRaises(ValueError):
                audio_duration("unused")
        with patch("video_studio.render.probe", return_value={
            "streams": [{"codec_type": "audio", "duration": "nan"}],
            "format": {"duration": "2.5"}}):
            self.assertEqual(audio_duration("unused"), 2.5)

    def test_incomplete_project_blocks_export(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Project("Sin medios")
            project.add_scene()
            self.assertTrue(validate_media(project, directory))
            with self.assertRaises(ValueError):
                render(project, directory, Path(directory) / "video.mp4")
            self.assertFalse((Path(directory) / "video.mp4").exists())

    def test_render_order_and_failure_cleanup(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            project = Project("Orden")
            for index in range(2):
                scene = project.add_scene()
                scene.script = str(index)
                scene.image = f"{index}.png"
                scene.audio = f"{index}.wav"
                (root / scene.image).write_bytes(b"\x89PNG\r\n\x1a\n")
                (root / scene.audio).write_bytes(b"audio")
            with patch("video_studio.render.validate_media", return_value=[]), \
                 patch("video_studio.render.audio_duration", return_value=1.01), \
                 patch("video_studio.render.run", side_effect=RuntimeError("fallo")) as run:
                with self.assertRaisesRegex(RuntimeError, "fallo"):
                    render(project, root, root / "video.mp4")
                args = run.call_args.args[0]
                self.assertIn(str((root / "0.png").resolve()), args)
                self.assertEqual(args[args.index("-frames:v") + 1], str(math.ceil(1.01 * 30)))
            self.assertEqual(list(root.glob(".render-*")), [])
            self.assertFalse((root / "video.mp4").exists())

    def test_render_joins_segments_in_order(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            project = Project("Orden")
            for index in range(2):
                scene = project.add_scene()
                scene.script = str(index)
                scene.image, scene.audio = f"{index}.png", f"{index}.wav"
            calls = []
            def execute(args, cwd=None):
                calls.append(args)
                work = Path(cwd)
                if args[-1].endswith(".wav"):
                    with wave.open(str(work / args[-1]), "wb") as audio:
                        audio.setparams((2, 2, 48000, 0, "NONE", "not compressed"))
                        audio.writeframes(b"\0" * 1920)
                elif args[-1] == "result.mp4":
                    self.assertEqual((work / "videos.txt").read_text(),
                                     "file 'scene-0.mp4'\nfile 'scene-1.mp4'\n")
                    (work / "result.mp4").write_bytes(b"video")
                return ""
            with patch("video_studio.render.validate_media", return_value=[]), \
                 patch("video_studio.render.audio_duration", return_value=0.1), \
                 patch("video_studio.render.run", side_effect=execute):
                output = render(project, root, root / "video.mp4")
            self.assertEqual(output.read_bytes(), b"video")
            self.assertEqual([call[-1] for call in calls],
                             ["scene-0.mp4", "scene-0.wav", "scene-1.mp4", "scene-1.wav", "result.mp4"])
