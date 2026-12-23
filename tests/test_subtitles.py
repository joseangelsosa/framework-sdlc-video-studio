from dataclasses import asdict
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave

from video_studio.project import Project
from video_studio.subtitles import Cue, estimate_cues, scene_cues, timeline_cues, validate_cues
from video_studio.timeline import Clip
from test_render_integration import png


class SubtitleTests(unittest.TestCase):
    def make_project(self):
        project = Project("Subtítulos", clips=[])
        project.subtitles_enabled = True
        scene = project.add_scene()
        scene.script = "Primera frase. Segunda frase."
        scene.audio = "voice.wav"
        scene.narration = {"duration_seconds": 4}
        project.clips = [Clip("voice", scene.id, "audio", 30, 150)]
        return project, scene

    def test_estimates_cover_audio_and_keep_text(self):
        cues = estimate_cues("Primera frase. Segunda frase.", 120)
        self.assertEqual(cues[0].start, 0)
        self.assertEqual(cues[-1].end, 120)
        self.assertEqual(" ".join(c.text for c in cues), "Primera frase. Segunda frase.")
        validate_cues(cues, 120)
        self.assertEqual(estimate_cues("", 120), [])

    def test_voice_move_trim_and_source_offset(self):
        project, scene = self.make_project()
        scene.subtitle_cues = [asdict(Cue(0, 60, "Uno")), asdict(Cue(60, 120, "Dos"))]
        project.clips[0].start, project.clips[0].end, project.clips[0].offset = 90, 150, 30
        self.assertEqual(timeline_cues(project), [Cue(90, 120, "Uno"), Cue(120, 150, "Dos")])
        project.subtitles_enabled = False
        self.assertEqual(timeline_cues(project), [])

    def test_invalid_times_are_rejected(self):
        with self.assertRaises(ValueError):
            validate_cues([Cue(0, 40, "Uno"), Cue(30, 50, "Dos")], 60)
        with self.assertRaises(ValueError):
            validate_cues([Cue(0, 61, "Uno")], 60)

    def test_persistence_and_legacy_defaults(self):
        project, scene = self.make_project()
        scene.subtitle_cues = [asdict(Cue(0, 120, "Texto editado"))]
        project.subtitle_size = 6
        with tempfile.TemporaryDirectory() as directory:
            project.save(directory)
            restored = Project.load(directory)
            self.assertEqual(restored.subtitle_size, 6)
            self.assertEqual(scene_cues(restored.scenes[0], restored.clips), [Cue(0, 120, "Texto editado")])
            import json
            path = Path(directory) / "project.json"
            data = json.loads(path.read_text())
            del data["subtitles_enabled"], data["subtitle_size"], data["scenes"][0]["subtitle_cues"]
            path.write_text(json.dumps(data))
            legacy = Project.load(directory)
            self.assertTrue(legacy.subtitles_enabled)
            self.assertIsNone(legacy.scenes[0].subtitle_cues)

    def test_style_defaults_and_saved_preferences(self):
        project = Project("Nuevo", clips=[])
        self.assertTrue(project.subtitles_enabled)
        self.assertEqual((project.subtitle_color, project.subtitle_opacity), ("white", 0.68))
        project.subtitles_enabled = True
        project.subtitle_size = 7
        project.subtitle_color = "black"
        project.subtitle_opacity = 0.25
        with tempfile.TemporaryDirectory() as directory:
            project.save(directory)
            restored = Project.load(directory)
            self.assertTrue(restored.subtitles_enabled)
            self.assertEqual((restored.subtitle_size, restored.subtitle_color, restored.subtitle_opacity),
                             (7, "black", 0.25))
            path = Path(directory) / "project.json"
            data = json.loads(path.read_text())
            del data["subtitle_color"], data["subtitle_opacity"]
            path.write_text(json.dumps(data))
            legacy = Project.load(directory)
            self.assertTrue(legacy.subtitles_enabled)
            self.assertEqual(legacy.subtitle_size, 7)
            self.assertEqual((legacy.subtitle_color, legacy.subtitle_opacity), ("white", 0.68))

    def test_explicit_disabled_preference_survives_without_style(self):
        project = Project("Subtítulos", subtitles_enabled=False)
        with tempfile.TemporaryDirectory() as directory:
            project.save(directory)
            self.assertFalse(Project.load(directory).subtitles_enabled)
            path = Path(directory) / "project.json"
            data = json.loads(path.read_text())
            del data["subtitle_color"], data["subtitle_opacity"]
            path.write_text(json.dumps(data))
            self.assertFalse(Project.load(directory).subtitles_enabled)

    def test_invalid_styles_are_rejected_on_load(self):
        with tempfile.TemporaryDirectory() as directory:
            Project("Prueba").save(directory)
            path = Path(directory) / "project.json"
            original = json.loads(path.read_text())
            for key, value in (("subtitle_color", "red"), ("subtitle_opacity", -0.1),
                               ("subtitle_opacity", 1.1), ("subtitle_opacity", "0.5"),
                               ("subtitle_size", 9)):
                with self.subTest(key=key, value=value):
                    path.write_text(json.dumps({**original, key: value}))
                    with self.assertRaises(ValueError):
                        Project.load(directory)

    @unittest.skipUnless(sys.platform == "darwin" and shutil.which("ffmpeg"),
                         "CoreText y FFmpeg necesarios")
    def test_rendered_style_colors_opacity_and_size(self):
        from video_studio.subtitle_image import render_subtitle

        with tempfile.TemporaryDirectory() as directory:
            def pixels(color, opacity, size):
                path = Path(directory) / f"{color}-{opacity}-{size}.png"
                render_subtitle("Texto de prueba", 640, 360, size, path, color, opacity)
                return subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(path),
                                                "-f", "rawvideo", "-pix_fmt", "rgba", "-"])

            def pixel(data, x, y):
                offset = (y * 640 + x) * 4
                return tuple(data[offset:offset + 4])

            white = pixels("white", 0.25, 4)
            black = pixels("black", 0.75, 4)
            large = pixels("white", 0.25, 8)
            self.assertEqual(len(white), 640 * 360 * 4)
            white_bg = pixel(white, 40, 325)
            black_bg = pixel(black, 40, 325)
            self.assertLess(max(white_bg[:3]), 5)
            self.assertGreater(min(black_bg[:3]), 250)
            self.assertAlmostEqual(white_bg[3], 64, delta=2)
            self.assertAlmostEqual(black_bg[3], 191, delta=2)
            self.assertEqual(pixel(white, 10, 10)[3], 0)
            self.assertNotEqual(white, large)
            self.assertNotEqual(pixel(white, 40, 305)[3], pixel(large, 40, 305)[3])

    @unittest.skipUnless(sys.platform == "darwin" and shutil.which("ffmpeg") and shutil.which("ffprobe"),
                         "CoreText y FFmpeg necesarios")
    def test_real_render_caption_only_during_voice_cue(self):
        from video_studio.render import render_timeline

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            project = Project("Prueba", clips=[])
            project.subtitles_enabled = True
            project.subtitle_color = "black"
            project.subtitle_opacity = 0.75
            scene = project.add_scene()
            scene.script, scene.image, scene.audio = "Hola mundo", "image.png", "voice.wav"
            scene.narration = {"duration_seconds": 2}
            scene.subtitle_cues = [asdict(Cue(0, 30, "¡Hola mundo!"))]
            png(root / scene.image, (60, 110, 180))
            with wave.open(str(root / scene.audio), "wb") as audio:
                audio.setparams((1, 2, 24000, 0, "NONE", "not compressed"))
                audio.writeframes(b"\0\0" * 48000)
            project.clips = [Clip("image", scene.id, "image", 0, 60),
                             Clip("voice", scene.id, "audio", 0, 60)]
            for preview in (True, False):
                output = render_timeline(project, root, root / f"out-{preview}.mp4", resolution="360p", preview=preview)

                def frame(seconds):
                    return subprocess.check_output(["ffmpeg", "-v", "error", "-ss", str(seconds), "-i", str(output),
                                                    "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])

                width, height = (480, 270) if preview else (640, 360)
                early, late = frame(.5), frame(1.5)
                self.assertEqual(len(early), width * height * 3)
                bottom = (int(height * .80) * width + 30) * 3
                self.assertNotEqual(early[bottom:bottom + 15000], late[bottom:bottom + 15000])
                background = (int(height * .90) * width + int(width * .06)) * 3
                self.assertGreater(min(early[background:background + 3]), 165)
                self.assertLess(max(late[background:background + 3]), 30)

            from video_studio.ripple import toggle_subtitle_link
            from video_studio.timeline import move_clips
            toggle_subtitle_link(project, "voice")
            move_clips(project, ["subtitle:voice"], 30)
            for preview in (True, False):
                output = render_timeline(project, root, root / f"shifted-{preview}.mp4", resolution="360p", preview=preview)
                width, height = (480, 270) if preview else (640, 360)
                early, late = frame(.5), frame(1.5)
                background = (int(height * .90) * width + int(width * .06)) * 3
                self.assertLess(max(early[background:background + 3]), 30)
                self.assertGreater(min(late[background:background + 3]), 165)

            project.subtitles_enabled = False
            output = render_timeline(project, root, root / "disabled.mp4", preview=True)
            disabled = frame(.5)
            background = (int(270 * .90) * 480 + int(480 * .06)) * 3
            self.assertLess(max(disabled[background:background + 3]), 30)
