import base64
from io import BytesIO
import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from video_studio import session_video
from video_studio.video_clips import inspect_video
from video_studio.video_preparation import prepare_proxy
from test_video_preparation import make_video

PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII=")
SOURCE_ID = "a" * 32


def simulated_ai_zip(source_frames, source_id=SOURCE_ID, extra=None):
    """Respuesta de IA que contiene únicamente instrucciones y cortinillas."""
    contract = session_video.metadata_example(source_id, source_frames)
    contract.update(source_language="es")
    contract["segments"] = [
        {"start_seconds": 0.2, "end_seconds": 0.8, "audio": "original", "script": "Texto original."},
        {"start_seconds": 1, "end_seconds": 1.8, "audio": "script", "script": "Resumen de la demo."}]
    stream = BytesIO()
    with ZipFile(stream, "w") as archive:
        archive.writestr("session.json", json.dumps(contract))
        archive.writestr("INICIO.png", PNG)
        archive.writestr("FIN.png", PNG)
        if extra:
            archive.writestr(extra, b"unwanted")
    return stream.getvalue()


class MetadataSessionTests(unittest.TestCase):
    def test_simulated_ai_response_uses_retained_original(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            original, proxy = root / "original.mp4", root / "proxy.mp4"
            make_video(original)
            prepare_proxy(original, proxy)
            frames, _ = inspect_video(original)
            prompt = session_video.metadata_prompt(SOURCE_ID, frames)
            self.assertIn(SOURCE_ID, prompt)
            self.assertIn("No incluyas ningún vídeo", prompt)
            data = simulated_ai_zip(frames)
            with ZipFile(BytesIO(data)) as archive:
                self.assertEqual(set(archive.namelist()), {"session.json", "INICIO.png", "FIN.png"})
            project, folder = session_video.create_from_session(data, root / "projects",
                                                                original_video=original, source_id=SOURCE_ID)
            resources = {scene.video for scene in project.scenes if scene.video}
            self.assertEqual(len(resources), 1)
            self.assertEqual((folder / resources.pop()).read_bytes(), original.read_bytes())
            self.assertTrue(original.exists())
            self.assertEqual([c.offset for c in project.clips if c.kind == "video"], [6, 30])
            self.assertEqual([c.kind for c in project.clips if c.kind in ("audio", "video_audio")],
                             ["video_audio", "audio"])

    def test_rejects_missing_original_wrong_session_duration_and_video(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            original = root / "original.mp4"
            make_video(original)
            frames, _ = inspect_video(original)
            for data, video, identifier in (
                (simulated_ai_zip(frames), None, SOURCE_ID),
                (simulated_ai_zip(frames, "b" * 32), original, SOURCE_ID),
                (simulated_ai_zip(frames + 1), original, SOURCE_ID),
                (simulated_ai_zip(frames, extra="sesion.mp4"), original, SOURCE_ID),
            ):
                with self.subTest(identifier=identifier, video=video):
                    with self.assertRaises(ValueError):
                        session_video.create_from_session(data, root / "projects", original_video=video,
                                                          source_id=identifier)
                    self.assertTrue(original.exists())
                    self.assertFalse((root / "projects").exists())
