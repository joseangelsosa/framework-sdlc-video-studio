import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import wave

from video_studio import narration
from video_studio.project import Project, Scene, validate
from video_studio.pronunciation import from_rows, spoken_text, text_hash, validate_map
from video_studio.subtitles import scene_cues


class PronunciationTests(unittest.TestCase):
    def test_exact_whole_terms_longest_first_without_cascades(self):
        entries = {"MAR": "mar", "MAR AZUL": "océano", "mar": "agua", "R+": "erre"}
        self.assertEqual(spoken_text("MAR AZUL, MAR; mar. MARINO R+.", entries),
                         "océano, mar; agua. MARINO erre.")
        self.assertEqual(spoken_text("ÉCOLE école ÉCOLES _ÉCOLE", {"ÉCOLE": "escuela"}),
                         "escuela école ÉCOLES _ÉCOLE")
        self.assertEqual(spoken_text("Sin cambios"), "Sin cambios")

    def test_invalid_and_duplicate_entries(self):
        for entries in (None, [], {"": "lectura"}, {"término": " "}, {" término": "lectura"}):
            with self.subTest(entries=entries), self.assertRaises(ValueError):
                validate_map(entries)
        with self.assertRaises(ValueError):
            from_rows([{"term": " término ", "reading": "lectura"},
                       {"term": "término", "reading": "otra"}])
        self.assertEqual(from_rows([{"term": " X ", "reading": " equis "}]), {"X": "equis"})

    def test_synthesis_uses_map_and_subtitles_keep_original(self):
        def synthesize(args, **kwargs):
            request = json.loads(kwargs["input"])
            self.assertEqual("".join(request["segments"]), "La marca equis llega.")
            with wave.open(request["output"], "wb") as audio:
                audio.setparams((1, 2, 24000, 0, "NONE", "not compressed"))
                audio.writeframes(b"\0\0" * 2400)
            return subprocess.CompletedProcess(args, 0, '{"model":"test"}', "")
        scene = Scene(script="La marca X llega.")
        entries = {"X": "equis"}
        with tempfile.TemporaryDirectory() as root:
            with patch("video_studio.narration.subprocess.run", side_effect=synthesize):
                narration.generate(scene, root, sys.executable, "es", "ef_dora", .9,
                                   pronunciations=entries)
            self.assertEqual(scene.script, "La marca X llega.")
            self.assertEqual(scene.narration["spoken_text_sha256"], text_hash("La marca equis llega."))
            self.assertEqual(narration.narration_status(scene, pronunciations=entries), "Lista")
            self.assertIn("X", " ".join(c.text for c in scene_cues(scene, [])))
            self.assertEqual(narration.narration_status(scene, pronunciations={"X": "otra"}), "Desactualizada")
            self.assertEqual(narration.narration_status(scene, pronunciations={"Y": "otra"}), "Desactualizada")
            self.assertEqual(narration.narration_status(scene, pronunciations={**entries, "Y": "otra"}), "Lista")

    def test_legacy_generated_audio_and_imported_audio(self):
        generated = Scene(script="Marca X", audio="voice.wav",
                          narration={"text_sha256": text_hash("Marca X")})
        imported = Scene(script="Marca X", audio="import.wav", narration={"imported": True})
        self.assertEqual(narration.narration_status(generated), "Lista")
        self.assertEqual(narration.narration_status(generated, pronunciations={"X": "equis"}), "Desactualizada")
        self.assertEqual(narration.narration_status(imported, pronunciations={"X": "equis"}), "Lista")

    def test_project_persistence_and_stale_validation(self):
        scene = Scene(script="Marca X", audio="voice.wav",
                      narration={"text_sha256": text_hash("Marca X"), "spoken_text_sha256": text_hash("Marca equis")})
        project = Project("Prueba", scenes=[scene], pronunciations={"X": "equis"})
        with tempfile.TemporaryDirectory() as root:
            project.save(root)
            restored = Project.load(root)
            self.assertEqual(restored.pronunciations, {"X": "equis"})
            restored.pronunciations["X"] = "otra"
            self.assertTrue(any("regenerarse" in error for error in validate(restored, root)))
            path = Path(root) / "project.json"
            data = json.loads(path.read_text())
            data["pronunciations"] = {"X": ""}
            path.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                Project.load(root)

    def test_preview_uses_project_voice_and_temporary_audio(self):
        def synthesize(scene, root, interpreter, language, voice, speed):
            self.assertEqual((language, voice, speed), ("es", "em_alex", .8))
            self.assertEqual(scene.script, "lectura")
            (Path(root) / "sample.wav").write_bytes(b"sample")
            scene.audio = "sample.wav"
        with patch("video_studio.narration.generate", side_effect=synthesize):
            result = narration.preview_pronunciation("lectura", sys.executable,
                                                      {"language": "es", "voice": "em_alex", "speed": .8})
        self.assertEqual(result, b"sample")
