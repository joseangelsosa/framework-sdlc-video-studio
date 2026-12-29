import tempfile
import unittest

from video_studio.project import Project, Scene
from video_studio.timeline import Clip
from video_studio.video_range import automatic_range, current_bounds, set_automatic, set_boundary, video_range
from video_studio.timeline_view import STYLE_AND_SCRIPT, timeline_html


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        self.project = Project("Edición", scenes=[Scene(id="s")], clips=[
            Clip("i", "s", "image", 30, 120), Clip("a", "s", "audio", 45, 150)])

    def test_auto_follows_clips(self):
        self.assertTrue(automatic_range(self.project))
        self.assertEqual(video_range(self.project), (30, 150))
        self.project.clips[0].start = 15
        self.project.clips[1].end = 210
        self.assertEqual(current_bounds(self.project), (15, 210))

    def test_auto_includes_music_before_and_after_blocks(self):
        self.project.music = {"file": "music.mp3"}
        self.project.clips.append(Clip("m", "", "music", 0, 240))
        self.project.clips[0].start = 60
        self.project.clips[1].start = 60
        self.assertEqual(video_range(self.project), (0, 240))
        set_boundary(self.project, "start", 20)
        self.project.clips[-1].end = 270
        self.assertEqual(video_range(self.project), (20, 240))
        set_automatic(self.project)
        self.assertEqual(video_range(self.project), (0, 270))

    def test_auto_without_music_uses_remaining_clips(self):
        self.assertEqual(video_range(self.project), (30, 150))
        self.project.clips = []
        self.assertEqual(current_bounds(self.project), (0, 0))

    def test_manual_freezes_and_auto_restores(self):
        set_boundary(self.project, "start", 40)
        self.project.clips[1].end = 210
        self.assertEqual(video_range(self.project), (40, 150))
        with tempfile.TemporaryDirectory() as root:
            self.project.save(root)
            restored = Project.load(root)
            self.assertFalse(automatic_range(restored))
            self.assertEqual(video_range(restored), (40, 150))
            set_automatic(restored)
            self.assertEqual(video_range(restored), (30, 210))

    def test_legacy_and_invalid_marks(self):
        self.project.video_start, self.project.video_end = 10, 100
        self.assertFalse(automatic_range(self.project))
        with self.assertRaises(ValueError):
            set_boundary(self.project, "end", 5)
        self.assertEqual(video_range(self.project), (10, 100))

    def test_frame_and_marks(self):
        self.assertIn("overflow:auto", STYLE_AND_SCRIPT)
        self.assertIn(".vs-timeline-area", STYLE_AND_SCRIPT)
        self.assertIn("height:100dvh", STYLE_AND_SCRIPT)
        self.assertIn("aspect-ratio:16/9", STYLE_AND_SCRIPT)
        self.assertIn("width:104px; max-width:calc((100% - 6px)/2)", STYLE_AND_SCRIPT)
        self.assertIn("grid-template-columns:repeat(4,minmax(0,84px))", STYLE_AND_SCRIPT)
        self.assertIn("aspect-ratio:1", STYLE_AND_SCRIPT)
        self.assertIn("@media (max-width:850px)", STYLE_AND_SCRIPT)
        self.assertIn("minmax(230px,1fr) minmax(280px,1.2fr)", STYLE_AND_SCRIPT)
        self.assertIn("@media (max-width:560px)", STYLE_AND_SCRIPT)
        self.assertIn("@media (max-height:560px)", STYLE_AND_SCRIPT)
        self.assertIn(".vs-player-panel", STYLE_AND_SCRIPT)
        html = timeline_html(self.project, None)
        self.assertIn("vs-range-mark start", html)
        self.assertIn("vs-range-mark end", html)

    def test_theme_and_output_controls(self):
        from pathlib import Path
        source = (Path(__file__).resolve().parents[1] / "video_studio" / "ui.py").read_text()
        self.assertIn('ui.dark_mode(preferences["theme"] == "dark")', source)
        self.assertIn("on_click=toggle_theme", source)
        self.assertIn("on_click=toggle_language", source)
        self.assertIn("on_click=lambda: open_settings()", source)
        self.assertIn('data-live-plan', source)
        self.assertIn('data-live-action', source)
        for action in ("start", "play", "end"):
            self.assertIn(f'("{action}",', source)
        self.assertIn('data-live-volume', source)
        self.assertIn('data-live-meter', source)
        self.assertIn('ui.button("Exportar"', source)
        self.assertIn("set_automatic(project)", source)

    @unittest.skipUnless(__import__("shutil").which("ffmpeg") and __import__("shutil").which("ffprobe"),
                         "FFmpeg no disponible")
    def test_preview_and_export_use_auto_bounds(self):
        import wave
        from pathlib import Path
        from test_render_integration import png
        from video_studio.render import probe, render_timeline
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            png(root / "image.png", (50, 80, 120))
            with wave.open(str(root / "voice.wav"), "wb") as out:
                out.setparams((1, 2, 24000, 0, "NONE", "not compressed"))
                out.writeframes(b"\0\0" * 48000)
            self.project.scenes[0].script = "Prueba"
            self.project.scenes[0].image = "image.png"
            self.project.scenes[0].audio = "voice.wav"
            self.project.clips[0].end = 60
            self.project.clips[1].start = 30
            self.project.clips[1].end = 60
            for preview in (True, False):
                output = render_timeline(self.project, root, root / f"{preview}.mp4",
                                         resolution="360p", preview=preview)
                stream = next(s for s in probe(output)["streams"] if s["codec_type"] == "video")
                self.assertAlmostEqual(float(stream["duration"]), 1.0, delta=.1)
