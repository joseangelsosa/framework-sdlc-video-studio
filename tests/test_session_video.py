import base64
from io import BytesIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import wave
from zipfile import ZipFile

from video_studio import session_video
from video_studio.narration import fit_narration
from video_studio.project import Project
from video_studio.timeline import FPS, validate_clips

PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII=")


def package(contract=None, extra=()):
    contract = contract or session_video.example()
    stream = BytesIO()
    with ZipFile(stream, "w") as archive:
        archive.writestr("session.json", json.dumps(contract))
        archive.writestr("sesion.mp4", b"video")
        archive.writestr("INICIO.png", PNG)
        archive.writestr("FIN.png", PNG)
        for name, value in extra:
            archive.writestr(name, value)
    return stream.getvalue()


class SessionTests(unittest.TestCase):
    @patch("video_studio.session_video.inspect_video", return_value=(100 * FPS, True))
    def test_mixed_intervals_and_persistence(self, probe):
        data = session_video.example()
        data["source_language"] = "es"
        data["segments"][0].update(audio="original", script="Texto original de la sesión.")
        with tempfile.TemporaryDirectory() as directory:
            project, root = session_video.create_from_session(package(data), directory)
            validate_clips(project)
            restored = Project.load(root)
            videos = [c for c in restored.clips if c.kind == "video"]
            self.assertEqual([c.offset for c in videos], [12 * FPS, 35 * FPS])
            self.assertEqual(len({s.video for s in restored.scenes if s.video}), 1)
            self.assertEqual([c.kind for c in restored.clips if c.kind in ("audio", "video_audio")],
                             ["video_audio", "audio"])
            self.assertEqual(restored.scenes[2].narration_target_frames, 7 * FPS)
            self.assertEqual(restored.narration_defaults["language"], "es")

    def test_prompt_requests_language_and_complete_package(self):
        text = session_video.prompt()
        for term in ("transcripción", "pregúntame", "session.json", "original", "script", "ZIP"):
            self.assertIn(term, text)
        self.assertIn("Nunca superpongas", text)

    def test_translation_rejects_original(self):
        data = session_video.example()
        data["segments"][0].update(audio="original", script="Texto original de la sesión.")
        with self.assertRaisesRegex(ValueError, "idiomas"):
            session_video.validate_contract(data)

    def test_unsafe_and_missing_resources(self):
        for name in ("../outside", "/absolute", "folder/file"):
            with tempfile.TemporaryDirectory() as directory:
                with self.assertRaises(ValueError):
                    session_video.create_from_session(package(extra=((name, b"x"),)), directory)
                self.assertEqual(list(Path(directory).iterdir()), [])

    @patch("video_studio.session_video.inspect_video", return_value=(10 * FPS, True))
    def test_invalid_source_range_cleans_up(self, probe):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "duración"):
                session_video.create_from_session(package(), directory)
            self.assertEqual(list(Path(directory).iterdir()), [])

    @patch("video_studio.session_video.inspect_video", return_value=(100 * FPS, False))
    def test_original_requires_audio(self, probe):
        data = session_video.example()
        data["source_language"] = "es"
        data["segments"][0].update(audio="original", script="Texto original de la sesión.")
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "audio"):
                session_video.create_from_session(package(data), directory)

    def test_short_narration_padded_without_changing_samples(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "voice.wav"
            with wave.open(str(path), "wb") as stream:
                stream.setparams((1, 2, 24000, 0, "NONE", "not compressed"))
                stream.writeframes(b"\x01\x00" * 24000)
            fit_narration(path, 2 * FPS)
            with wave.open(str(path), "rb") as stream:
                self.assertEqual(stream.getnframes(), 48000)
                self.assertEqual(stream.readframes(1), b"\x01\x00")
