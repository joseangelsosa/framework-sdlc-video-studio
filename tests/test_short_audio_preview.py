import math
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import unittest
import wave

from video_studio.project import Project
from video_studio.render import probe, render_timeline
from video_studio.timeline import Clip
from test_render_integration import png


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg no disponible")
class ShortAudioPreviewTests(unittest.TestCase):
    def make_project(self, root):
        p = Project("Cortinilla", clips=[])
        scene = p.add_scene()
        scene.script, scene.image, scene.audio = "Voz breve", "scene.png", "voice.wav"
        png(root / scene.image, (255, 0, 0))
        with wave.open(str(root / scene.audio), "wb") as audio:
            audio.setparams((1, 2, 24000, 0, "NONE", "not compressed"))
            audio.writeframes(b"".join(struct.pack("<h", int(12000 * math.sin(2 * math.pi * 440 * n / 24000)))
                                       for n in range(9600)))
        curtain = p.add_scene()
        curtain.visual_only, curtain.linked, curtain.image = True, False, "curtain.png"
        png(root / curtain.image, (0, 255, 0))
        p.clips = [Clip("image", scene.id, "image", 0, 60),
                   Clip("voice", scene.id, "audio", 0, 30),
                   Clip("curtain", curtain.id, "image", 60, 120)]
        return p

    def test_preview_and_export_preserve_curtain_after_voice(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            p = self.make_project(root)
            for preview in (True, False):
                progress = []
                output = render_timeline(p, root, root / f"out-{preview}.mp4", resolution="360p", preview=preview,
                                         progress=lambda value, message: progress.append((value, message)))
                self.assertTrue(any(message == "Montando elementos visuales" for _, message in progress))
                self.assertTrue(any(message == "Codificando vídeo" for _, message in progress))
                self.assertTrue(all(0 <= value <= 1 for value, _ in progress))
                streams = probe(output)["streams"]
                for stream in streams:
                    if stream["codec_type"] in ("audio", "video"):
                        self.assertAlmostEqual(float(stream["duration"]), 4, delta=0.07)
                raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(output), "-vn",
                                               "-ac", "1", "-ar", "48000", "-f", "s16le", "-"])
                samples = struct.unpack("<" + "h" * (len(raw) // 2), raw)
                self.assertGreater(max(abs(v) for v in samples[:12000]), 1000)
                self.assertLess(max(abs(v) for v in samples[96000:]), 50)

    def test_crop_beyond_source_is_silent(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            p = self.make_project(root)
            p.video_start, p.video_end, p.video_auto = 20, 120, False
            output = render_timeline(p, root, root / "cropped.mp4", preview=True)
            video = next(s for s in probe(output)["streams"] if s["codec_type"] == "video")
            self.assertAlmostEqual(float(video["duration"]), 100 / 30, delta=0.07)


class PreviewStatusTests(unittest.TestCase):
    def test_busy_preview_has_visible_feedback(self):
        source = (Path(__file__).resolve().parents[1] / "video_studio/ui.py").read_text()
        handler = source.split("async def make_video(", 1)[1].split("async def check_project(", 1)[0]
        self.assertIn('if state["busy"]:', handler)
        self.assertIn('notify("Espera a que termine la operación en curso"', handler)
