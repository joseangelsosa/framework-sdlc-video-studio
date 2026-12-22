"""Montaje real cuando FFmpeg está disponible."""
import math
from pathlib import Path
import shutil
import struct
import tempfile
import unittest
import wave
import zlib

from video_studio.project import Project
from video_studio.render import probe, render, run


def png(path, rgb):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff)
    pixels = (b"\0" + bytes(rgb) * 16) * 16
    header = struct.pack(">IIBBBBB", 16, 16, 8, 2, 0, 0, 0)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
                     + chunk(b"IDAT", zlib.compress(pixels)) + chunk(b"IEND", b""))


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg y FFprobe no disponibles")
class RenderIntegrationTests(unittest.TestCase):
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
