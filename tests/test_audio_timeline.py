import io
import json
import math
from pathlib import Path
import shutil
import struct
import tempfile
import unittest
from unittest.mock import patch
import wave

from video_studio import music
from video_studio.project import Project
from video_studio.timeline import Clip
from video_studio.video_range import cropped_clips, music_fade, set_boundary, video_range
from video_studio.waveform import svg_wave, waveform


class RangeTests(unittest.TestCase):
    def setUp(self):
        from video_studio.project import Scene
        self.project = Project("Prueba", scenes=[Scene(id="s")], music={"file": "music.mp3"}, clips=[Clip("i", "s", "image", 0, 300),
                                               Clip("a", "s", "audio", 0, 300, 10),
                                               Clip("m", "", "music", 0, 300)])

    def test_marks_and_persistence(self):
        set_boundary(self.project, "start", 30)
        set_boundary(self.project, "end", 180)
        with self.assertRaises(ValueError):
            set_boundary(self.project, "end", 20)
        with self.assertRaises(ValueError):
            set_boundary(self.project, "start", 180)
        with tempfile.TemporaryDirectory() as root:
            self.project.save(root)
            loaded = Project.load(root)
            self.assertEqual(video_range(loaded), (30, 180))
        cropped = cropped_clips(self.project.clips, 30, 180)
        self.assertEqual((cropped[1].start, cropped[1].end, cropped[1].offset), (0, 150, 40))
        self.assertEqual(video_range(Project("Default", clips=self.project.clips)), (0, 300))

    def test_timeline_marks_and_wave_guide(self):
        from video_studio.timeline_view import timeline_html
        self.project.scenes[0].audio = "voice.wav"
        with tempfile.TemporaryDirectory() as root:
            with patch("video_studio.waveform.waveform", return_value=(90, (.2, .5))):
                html = timeline_html(self.project, "s", root=root)
        self.assertIn('class="vs-wave"', html)
        self.assertIn('data-duration="90"', html)
        self.assertIn("Fin del audio", html)
        self.assertIn("vs-range-mark start", html)
        self.assertIn("vs-range-mark end", html)

    def test_fade(self):
        self.assertIn("st=8.000000000:d=2.000000000", music_fade(10, 0, 10))
        self.assertIn("st=0.000000000:d=0.500000000", music_fade(.5, 0, .5))
        self.assertIn("st=0.000000000:d=1.000000000", music_fade(1, 9, 10))


class PixabayTests(unittest.TestCase):
    def test_catalog_and_urls(self):
        self.assertEqual(len(music.CATALOG), 7)
        for item in music.CATALOG.values():
            self.assertEqual(music.validate_url(item["page"]), item["page"])
        for url in ("http://pixabay.com/music/a-123/", "https://pixabay.com.evil.test/music/a-123/",
                    "https://pixabay.com@evil.test/music/a-123/", "https://127.0.0.1/music/a-123/",
                    "https://pixabay.com/music/search/foo/"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                music.validate_url(url)

    def test_import_audio_validates_before_copying(self):
        with tempfile.TemporaryDirectory() as root:
            with patch("video_studio.render.audio_duration", return_value=2):
                result = music.store_audio(root, "pista-642002.mp3", b"audio")
            self.assertEqual((Path(root) / result["file"]).read_bytes(), b"audio")
            self.assertEqual(result["source"], music.track_page("642002"))

    def test_invalid_audio_leaves_existing_files_untouched(self):
        with tempfile.TemporaryDirectory() as root:
            with patch("video_studio.render.audio_duration", side_effect=ValueError("Audio inválido")):
                with self.assertRaises(ValueError):
                    music.store_audio(root, "pista.mp3", b"incorrecto")
            self.assertEqual(list((Path(root) / "assets/music").iterdir()), [])
            with self.assertRaises(ValueError):
                music.store_audio(root, "pista.exe", b"datos")


@unittest.skipUnless(shutil.which("ffmpeg"), "FFmpeg no disponible")
class WaveformTests(unittest.TestCase):
    def test_real_peaks_and_view(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "voice.wav"
            with wave.open(str(path), "wb") as out:
                out.setparams((1, 2, 24000, 0, "NONE", "not compressed"))
                out.writeframes(b"".join(struct.pack("<h", int(12000 * math.sin(2 * math.pi * 440 * i / 24000)))
                                         for i in range(24000)))
            data = waveform(path)
            self.assertEqual(data[0], 30)
            self.assertTrue(any(x > .2 for x in data[1]))
            self.assertIn('viewBox="5 0 15 32"', svg_wave(data, "a", 5, 15))
            self.assertIn("<pattern", svg_wave(data, "m", 0, 60, repeat=True))
            self.assertNotIn("<pattern", svg_wave(data, "a", 0, 60))
            self.assertIsNone(waveform(Path(root) / "missing"))


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg no disponible")
class AudioRenderTests(unittest.TestCase):
    def test_export_range_and_fade(self):
        import subprocess
        from test_render_integration import png
        from video_studio.project import Scene
        from video_studio.render import render_timeline
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            png(root / "image.png", (50, 80, 120))
            for filename in ("voice.wav", "music.wav"):
                with wave.open(str(root / filename), "wb") as out:
                    out.setparams((1, 2, 24000, 0, "NONE", "not compressed"))
                    out.writeframes(b"".join(struct.pack("<h", int(12000 * math.sin(2 * math.pi * 440 * i / 24000)))
                                             for i in range(4 * 24000)))
            scene = Scene(id="s", script="Prueba", image="image.png", audio="voice.wav")
            project = Project("Prueba", scenes=[scene], music={"file": "music.wav"}, voice_volume=0,
                              music_volume=1, video_start=30, video_end=105,
                              clips=[Clip("i", "s", "image", 0, 120),
                                     Clip("a", "s", "audio", 0, 120),
                                     Clip("m", "", "music", 0, 120)])
            output = render_timeline(project, root, root / "out.mp4", preview=True)
            pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(output), "-vn", "-ac", "1",
                                  "-ar", "24000", "-f", "s16le", "pipe:1"],
                                 capture_output=True, check=True).stdout
            samples = struct.unpack("<" + "h" * (len(pcm) // 2), pcm)
            self.assertAlmostEqual(len(samples) / 24000, 2.5, delta=.08)
            def rms(part):
                return math.sqrt(sum(x * x for x in part) / len(part))
            self.assertGreater(rms(samples[2400:4800]), rms(samples[-3500:-1100]) * 2)
