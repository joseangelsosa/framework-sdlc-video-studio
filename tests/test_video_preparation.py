import base64
from io import BytesIO
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from zipfile import ZipFile

from video_studio import session_video
from video_studio.render import probe
from video_studio.video_preparation import compatible_original, prepare_proxy

PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII=")


def make_video(path, duration=2):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=160x90:rate=30",
                    "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000", "-t", str(duration),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(path)], check=True)


def session_package(video):
    contract = session_video.example()
    contract["segments"] = [{"start_seconds": 0.2, "end_seconds": 1.2, "audio": "original",
                             "script": "Texto de referencia."}]
    contract["source_language"] = "es"
    out = BytesIO()
    with ZipFile(out, "w") as archive:
        archive.writestr("session.json", json.dumps(contract))
        archive.write(video, "sesion.mp4")
        archive.writestr("INICIO.png", PNG)
        archive.writestr("FIN.png", PNG)
    return out.getvalue()


class PreparationTests(unittest.TestCase):
    def test_proxy_and_original_keep_timeline_and_resources(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            original, proxy = root / "original.mp4", root / "proxy.mp4"
            make_video(original)
            prepare_proxy(original, proxy)
            frames, audio = compatible_original(proxy, original)
            self.assertTrue(audio)
            self.assertGreater(frames, 0)
            streams = probe(proxy)["streams"]
            video = next(s for s in streams if s["codec_type"] == "video")
            self.assertEqual(video["r_frame_rate"], "15/1")
            project, folder = session_video.create_from_session(session_package(proxy), root, original_video=original)
            resource = folder / project.scenes[1].video
            self.assertEqual(resource.read_bytes(), original.read_bytes())
            clip = next(c for c in project.clips if c.kind == "video")
            self.assertEqual(clip.offset, 6)

    def test_different_duration_rejected_without_partial_project(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            short, long = root / "short.mp4", root / "long.mp4"
            make_video(short, 1)
            make_video(long, 3)
            projects = root / "projects"
            with self.assertRaisesRegex(ValueError, "distinta duración"):
                session_video.create_from_session(session_package(short), projects, original_video=long)
            self.assertEqual(list(projects.iterdir()), [])

    def test_cannot_overwrite_original(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "original.mp4"
            with self.assertRaisesRegex(ValueError, "distinto"):
                prepare_proxy(path, path)
