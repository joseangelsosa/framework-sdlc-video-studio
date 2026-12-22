import json
import hashlib
from pathlib import Path
import tempfile
import unittest

from video_studio.project import Project, asset_path, exchange, store_asset, validate


class ProjectTests(unittest.TestCase):
    def test_roundtrip_and_order(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Project("Viaje")
            first = project.add_scene()
            first.script = "Primera"
            second = project.add_scene()
            second.script = "Segunda"
            project.move(second.id, -1)
            project.save(directory)
            reopened = Project.load(directory)
            self.assertEqual([s.id for s in reopened.scenes], [second.id, first.id])
            self.assertEqual(reopened.scenes[1].script, "Primera")
            self.assertEqual(json.loads(json.dumps(exchange(reopened)))["scenes"][0]["id"], second.id)

    def test_missing_and_invalid_assets(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Project("Prueba")
            scene = project.add_scene()
            scene.script = "Guion"
            self.assertEqual(len(validate(project, directory)), 2)
            store_asset(directory, scene, "image", "bad.png", b"not an image")
            store_asset(directory, scene, "audio", "sound.wav", b"audio")
            self.assertIn("incompatible", validate(project, directory)[0])
            scene.image = "../outside.png"
            self.assertIn("inválida", validate(project, directory)[0])
            with self.assertRaises(ValueError):
                asset_path(directory, "../outside")

    def test_asset_import_and_contract(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Project("Contrato")
            scene = project.add_scene()
            scene.script = "Una escena"
            path = store_asset(directory, scene, "audio", "voice.wav", b"data")
            self.assertTrue(path.is_file())
            contract = exchange(project)["scenes"][0]
            self.assertEqual(contract["script"], scene.script)
            self.assertIn("scene_id", contract["image_required"])
            with self.assertRaises(ValueError):
                store_asset(directory, scene, "image", "bad.exe", b"data")

    def test_reject_unknown_version(self):
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / "project.json").write_text('{"version": 99}')
            with self.assertRaises(ValueError):
                Project.load(directory)

    def test_changed_script_rejects_generated_narration(self):
        project = Project("Narración")
        scene = project.add_scene()
        scene.script = "Nuevo"
        scene.narration = {"text_sha256": hashlib.sha256(b"Anterior").hexdigest()}
        with tempfile.TemporaryDirectory() as directory:
            self.assertTrue(any("guion cambió" in error for error in validate(project, directory)))
