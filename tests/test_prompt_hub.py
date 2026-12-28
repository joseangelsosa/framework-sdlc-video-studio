import base64
from io import BytesIO
import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from video_studio import prompt_profiles as profiles, session_video
from video_studio.video_clips import inspect_video
from test_video_preparation import make_video

PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII=")
SOURCE_ID = "c" * 32


class PromptHubTests(unittest.TestCase):
    def test_informative_visual_guidance_applies_to_profiles_and_policies(self):
        custom = profiles.new_profile("Resumen propio", "session", "Resume los acuerdos.")
        for policy in profiles.VISUAL_POLICIES:
            prompt = profiles.with_instructions(custom, session_video.mixed_prompt(SOURCE_ID, 60, policy), policy)
            for text in ("diapositiva", "Evita las galerías", "esquema o diagrama",
                         "movimiento", "no inventes datos"):
                self.assertIn(text, prompt)
        self.assertIn("Captura las pantallas informativas", profiles.defaults()["reunion"]["instructions"])
        self.assertIn("esquema o diagrama", session_video.metadata_prompt(SOURCE_ID, 60))

    def test_profiles_edit_restore_and_transfer(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "profiles.json"
            items = profiles.load_profiles(path)
            self.assertEqual(len(items), 7)
            original = profiles.defaults()["demo-corta"]
            items["demo-corta"] = {**original, "instructions": "Instrucciones propias."}
            custom = profiles.new_profile("Mi demo", "session", "Mostrar resultados.")
            items[custom["id"]] = custom
            profiles.save_profiles(items, path)
            restored = profiles.load_profiles(path)
            self.assertEqual(restored["demo-corta"]["instructions"], "Instrucciones propias.")
            imported = profiles.import_profile(json.loads(profiles.export_profile(custom)))
            self.assertNotEqual(imported["id"], custom["id"])
            self.assertEqual(imported["instructions"], custom["instructions"])
            restored["demo-corta"] = original
            profiles.save_profiles(restored, path)
            self.assertEqual(profiles.load_profiles(path)["demo-corta"], original)
            self.assertIn("Mostrar resultados.", profiles.with_instructions(custom, "Contrato"))

    def test_copy_creates_distinct_cards_without_changing_original(self):
        items = profiles.defaults()
        original = items["demo-corta"].copy()
        first = profiles.copy_profile(original, items)
        items[first["id"]] = first
        second = profiles.copy_profile(original, items)
        self.assertNotEqual(first["id"], second["id"])
        self.assertNotEqual(first["title"], second["title"])
        self.assertEqual(first["instructions"], original["instructions"])
        self.assertEqual(items["demo-corta"], original)

    def test_invalid_profile_rejected(self):
        with self.assertRaises(ValueError):
            profiles.import_profile({"format": "video-studio-prompt-profile", "version": 1,
                                     "profile": {"id": "../bad"}})

    def test_mixed_visuals_use_original_and_generated_image(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            original = root / "original.mp4"
            make_video(original)
            frames, _ = inspect_video(original)
            contract = session_video.mixed_example(SOURCE_ID, frames)
            contract.update(source_language="es")
            contract["segments"] = [
                {"start_seconds": 0.1, "end_seconds": 0.6, "audio": "original", "script": "Texto.",
                 "visual": {"kind": "video"}},
                {"start_seconds": 0.6, "end_seconds": 1.1, "audio": "script", "script": "Captura.",
                 "visual": {"kind": "capture", "at_seconds": 0.8}},
                {"start_seconds": 1.1, "end_seconds": 1.8, "audio": "script", "script": "Ilustración.",
                 "visual": {"kind": "image", "image": "ILUSTRACION.png"}}]
            package = BytesIO()
            with ZipFile(package, "w") as archive:
                archive.writestr("session.json", json.dumps(contract))
                for name in ("INICIO.png", "FIN.png", "ILUSTRACION.png"):
                    archive.writestr(name, PNG)
            project, folder = session_video.create_from_session(package.getvalue(), root / "projects",
                                                                original_video=original, source_id=SOURCE_ID)
            self.assertEqual([c.kind for c in project.clips if c.kind in ("image", "video")],
                             ["image", "video", "image", "image", "image"])
            self.assertTrue((folder / project.scenes[2].image).is_file())
            self.assertEqual((folder / project.scenes[3].image).read_bytes(), PNG)
            self.assertEqual((folder / project.scenes[1].video).read_bytes(), original.read_bytes())

    def test_capture_outside_source_rejected(self):
        contract = session_video.mixed_example(SOURCE_ID, 60)
        contract["segments"][0]["visual"] = {"kind": "capture", "at_seconds": 3}
        with self.assertRaisesRegex(ValueError, "captura"):
            session_video.validate_contract(contract)
