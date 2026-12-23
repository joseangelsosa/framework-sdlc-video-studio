"""Montaje real cuando FFmpeg está disponible."""
import math
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import unittest
import wave
import zlib

from video_studio.project import Project
from video_studio.render import probe, render, render_timeline, run
from video_studio.timeline import Clip


def png(path, rgb):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff)
    pixels = (b"\0" + bytes(rgb) * 16) * 16
    header = struct.pack(">IIBBBBB", 16, 16, 8, 2, 0, 0, 0)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
                     + chunk(b"IDAT", zlib.compress(pixels)) + chunk(b"IEND", b""))


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg y FFprobe no disponibles")
class RenderIntegrationTests(unittest.TestCase):
    def test_music_activation_in_preview_and_export(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            project = Project("Música activa", clips=[])
            scene = project.add_scene()
            scene.visual_only, scene.image = True, "image.png"
            png(root / scene.image, (60, 110, 180))
            music = root / "music.wav"
            with wave.open(str(music), "wb") as audio:
                audio.setparams((1, 2, 24000, 0, "NONE", "not compressed"))
                audio.writeframes(b"".join(struct.pack("<h", int(12000 * math.sin(2 * math.pi * 440 * n / 24000)))
                                           for n in range(24000)))
            project.music = {"file": music.name, "title": "Música de prueba"}
            project.clips = [Clip("image", scene.id, "image", 0, 30), Clip("music", "", "music", 0, 45)]

            def amplitude(output):
                samples = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(output), "-vn",
                                                   "-ac", "1", "-f", "s16le", "-"])
                return max(abs(value[0]) for value in struct.iter_unpack("<h", samples))

            for preview in (True, False):
                project.music_enabled = True
                enabled = render_timeline(project, root, root / f"on-{preview}.mp4", resolution="360p", preview=preview)
                self.assertGreater(amplitude(enabled), 100)
                project.music_enabled = False
                disabled = render_timeline(project, root, root / f"off-{preview}.mp4", resolution="360p", preview=preview)
                self.assertLess(amplitude(disabled), 5)
                video = next(s for s in probe(disabled)["streams"] if s["codec_type"] == "video")
                self.assertAlmostEqual(float(video["duration"]), 1.5, delta=.06)
            self.assertTrue(music.is_file())
            self.assertEqual(project.music_volume, .2)

    def test_two_scenes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            project = Project("Dos escenas")
            for index, color in enumerate(((255, 0, 0), (0, 0, 255))):
                scene = project.add_scene()
                scene.script = f"Escena {index + 1}"
                scene.image, scene.audio = f"{index}.png", f"{index}.wav"
                png(root / scene.image, color)
                with wave.open(str(root / scene.audio), "wb") as audio:
                    audio.setparams((1, 2, 24000, 0, "NONE", "not compressed"))
                    samples = (int(1000 * math.sin(2 * math.pi * (440 + 220 * index) * n / 24000))
                               for n in range(12000))
                    audio.writeframes(b"".join(struct.pack("<h", sample) for sample in samples))
            output = render(project, root, root / "video.mp4")
            streams = probe(output)["streams"]
            video = next(s for s in streams if s["codec_type"] == "video")
            self.assertEqual((video["codec_name"], video["width"], video["height"]), ("h264", 1920, 1080))
            self.assertTrue(any(s["codec_name"] == "aac" for s in streams))
            self.assertAlmostEqual(float(video["duration"]), 1.0, delta=0.1)
