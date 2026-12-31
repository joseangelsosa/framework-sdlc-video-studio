"""Contratos de sesión de la entrada moderna."""
from pathlib import Path
import tempfile
import unittest

from video_studio.modern_session import ModernSession
from video_studio.project import Project
from video_studio.timeline import editor_clips


class ModernSessionTests(unittest.TestCase):
    def setUp(self):
        self.session = ModernSession()

    def tearDown(self):
        self.session.close()

    def test_create_select_and_history(self):
        self.session.create("Prueba")
        scene = self.session.add_block()
        clip = next(c for c in editor_clips(self.session.project) if c.scene_id == scene.id)
        self.session.select([clip.id, "inexistente"], clip.id)
        self.assertEqual(self.session.scene().id, scene.id)
        self.assertEqual(self.session.state["selected_ids"], [clip.id])
        self.session.undo(0)
        self.assertFalse(self.session.project.scenes)

    def test_archive_roundtrip_and_original_entrypoint(self):
        self.session.create("Prueba")
        self.session.add_block()
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "prueba.zip"
            self.session.save(target)
            self.session.open(target)
            self.assertEqual(self.session.project.title, "Prueba")
            self.assertEqual(len(self.session.project.scenes), 1)
            Project.from_data(__import__("dataclasses").asdict(self.session.project))

    def test_operation_protects_active_workspace(self):
        self.session.create()
        root = self.session.root
        with self.session.operation():
            with self.assertRaises(ValueError):
                self.session.create("Otro")
            self.assertTrue(root.exists())
        self.assertFalse(self.session.busy)
