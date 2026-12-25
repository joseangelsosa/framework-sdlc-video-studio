import shutil
import subprocess
import tempfile
import unittest
import wave
from pathlib import Path

from video_studio.narration import voice_config
from video_studio.project import Project, Scene
from video_studio.render import render_timeline
from video_studio.timeline import append_scene


class TransitionTests(unittest.TestCase):
    def test_project_voice_and_override(self):
        scene = Scene(script="La historia del barco")
        defaults = {"language": "en-GB", "voice": "bm_george", "speed": 1.1}
        self.assertEqual(voice_config(scene, defaults), ("en-GB", "bm_george", 1.1))
        scene.voice_settings = {"automatic": True}
        self.assertEqual(voice_config(scene, defaults), ("es", "ef_dora", 0.9))
        scene.voice_settings = {"inherit": True}
        self.assertEqual(voice_config(scene, defaults), ("en-GB", "bm_george", 1.1))

    def test_project_voice_survives_reopening(self):
        defaults = {"language": "es", "voice": "em_alex", "speed": 0.9}
        project = Project("Voz", scenes=[Scene(script="La historia del barco")],
                          narration_defaults=defaults)
        with tempfile.TemporaryDirectory() as directory:
            project.save(directory)
            reopened = Project.load(directory)
            self.assertEqual(reopened.narration_defaults, defaults)
            self.assertEqual(voice_config(reopened.scenes[0], reopened.narration_defaults),
                             ("es", "em_alex", 0.9))

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg no disponible")
    def test_dissolve_preserves_duration(self):
        from test_render_integration import png
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            project = Project("Disolución", clips=[])
            for i, color in enumerate(((255, 0, 0), (0, 0, 255))):
                scene = project.add_scene()
                scene.script = str(i)
                scene.image, scene.audio = f"{i}.png", f"{i}.wav"
                png(root / scene.image, color)
                with wave.open(str(root / scene.audio), "wb") as audio:
                    audio.setparams((1, 2, 24000, 0, "NONE", "not compressed"))
                    audio.writeframes(b"\0\0" * 24000)
                append_scene(project, scene, 30)
            output = render_timeline(project, root, root / "preview.mp4", preview=True)

            def pixel(frame):
                result = subprocess.run(
                    ["ffmpeg", "-v", "error", "-i", str(output), "-vf",
                     f"select=eq(n\\,{frame}),scale=1:1,format=rgb24", "-frames:v", "1",
                     "-f", "rawvideo", "-"], capture_output=True, check=True)
                return tuple(result.stdout[:3])

            red, mixed, blue = pixel(20), pixel(37), pixel(50)
            self.assertGreater(red[0], red[2] + 100)
            self.assertGreater(mixed[0], 40)
            self.assertGreater(mixed[2], 40)
            self.assertGreater(blue[2], blue[0] + 100)
            from video_studio.render import probe
            video = next(s for s in probe(output)["streams"] if s["codec_type"] == "video")
            self.assertEqual(int(video["nb_frames"]), 60)
            from video_studio.video_clips import dissolve_key
            visuals = sorted((c for c in project.clips if c.kind == "image"), key=lambda c: c.start)
            project.dissolves[dissolve_key(*visuals)] = False
            output = render_timeline(project, root, root / "sin-disolucion.mp4", preview=True)
            blue_without_dissolve = pixel(37)
            self.assertGreater(blue_without_dissolve[2], blue_without_dissolve[0] + 100)
            self.assertLess(blue_without_dissolve[0], 40)
