import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import wave

from video_studio.narration import generate, segments
from video_studio.project import Scene


class NarrationTests(unittest.TestCase):
    def test_segments_preserve_text(self):
        text = ("Una frase. Otra frase larga. " * 40) + "Fin."
        chunks = segments(text, 60)
        self.assertEqual("".join(chunks), text)
        self.assertTrue(all(len(chunk) <= 60 for chunk in chunks))

    def test_generation_associates_valid_audio(self):
        def synthesize(args, **kwargs):
            request = json.loads(kwargs["input"])
            self.assertEqual(request["voice"], "ef_dora")
            self.assertEqual("".join(request["segments"]), "Texto editado")
            self.assertEqual(kwargs["env"]["HF_HUB_OFFLINE"], "1")
            with wave.open(request["output"], "wb") as audio:
                audio.setparams((1, 2, 24000, 0, "NONE", "not compressed"))
                audio.writeframes(b"\0\0" * 2400)
            return subprocess.CompletedProcess(args, 0, '{"model":"test"}', "")
        with tempfile.TemporaryDirectory() as directory:
            scene = Scene(script="Hola")
            scene.script = "Texto editado"
            with patch("video_studio.narration.subprocess.run", side_effect=synthesize):
                metadata = generate(scene, directory, sys.executable, "es", "ef_dora", 0.9)
            self.assertTrue((Path(directory) / scene.audio).is_file())
            self.assertEqual(metadata["duration_seconds"], 0.1)
            self.assertEqual(len(metadata["text_sha256"]), 64)

    def test_failure_preserves_previous_audio(self):
        scene = Scene(script="Hola", audio="previous.wav", narration={"old": True})
        failed = subprocess.CompletedProcess([], 1, "", "missing model")
        with tempfile.TemporaryDirectory() as directory:
            with patch("video_studio.narration.subprocess.run", return_value=failed):
                with self.assertRaisesRegex(RuntimeError, "missing model"):
                    generate(scene, directory, sys.executable, "es", "ef_dora", 0.9)
        self.assertEqual(scene.audio, "previous.wav")
        self.assertEqual(scene.narration, {"old": True})

    def test_invalid_voice(self):
        with self.assertRaises(ValueError):
            generate(Scene(script="Hola"), ".", sys.executable, "es", "af_heart", 1)

    def test_invalid_wav_preserves_previous_audio(self):
        def synthesize(args, **kwargs):
            request = json.loads(kwargs["input"])
            Path(request["output"]).write_bytes(b"invalid")
            return subprocess.CompletedProcess(args, 0, '{"model":"test"}', "")
        scene = Scene(script="Hola", audio="previous.wav", narration={"old": True})
        with tempfile.TemporaryDirectory() as directory:
            with patch("video_studio.narration.subprocess.run", side_effect=synthesize):
                with self.assertRaisesRegex(ValueError, "WAV inválido"):
                    generate(scene, directory, sys.executable, "es", "ef_dora", 0.9)
        self.assertEqual((scene.audio, scene.narration), ("previous.wav", {"old": True}))
