import json
from pathlib import Path
import tempfile
import unittest

from video_studio.content import (add_content_scene, create_default_project, example,
                                  export_content, import_content, prompt)
from video_studio.image_track import CURTAIN_FRAMES
from video_studio.project import Project
from video_studio.timeline import FPS, validate_clips


class CurtainContractTests(unittest.TestCase):
    def test_prompt_and_example_describe_generated_curtains(self):
        data = example()
        self.assertEqual(data["version"], 2)
        self.assertIn("usar la misma imagen en ambas cortinillas o generar dos distintas", prompt())
        self.assertIn("el mismo nombre de archivo en image", prompt())
        self.assertIn("opening", prompt())
        self.assertIn("closing", prompt())
        for block, role in ((data["blocks"][0], "opening"), (data["blocks"][-1], "closing")):
            self.assertEqual(block["role"], role)
            self.assertTrue(block["visual_only"])
            self.assertEqual(block["script"], "")
            self.assertEqual(block["duration_seconds"], 2)
            self.assertTrue(block["image_prompt"])
        self.assertNotEqual(data["blocks"][0]["image"], data["blocks"][-1]["image"])

    def test_manual_project_and_insert_before_closing(self):
        project = create_default_project("Mi tema")
        self.assertEqual([s.role for s in project.scenes], ["opening", "content", "closing"])
        for scene in (project.scenes[0], project.scenes[-1]):
            clips = [c for c in project.clips if c.scene_id == scene.id]
            self.assertEqual([c.kind for c in clips], ["image"])
            self.assertEqual(clips[0].end - clips[0].start, CURTAIN_FRAMES)
            self.assertTrue(scene.pending_image)
        extra = add_content_scene(project)
        self.assertEqual(project.scenes[-2], extra)
        closing = next(c for c in project.clips if c.scene_id == project.scenes[-1].id)
        self.assertEqual(closing.end, max(c.end for c in project.clips))
        self.assertEqual(closing.end - closing.start, 2 * FPS)
        validate_clips(project)
        with tempfile.TemporaryDirectory() as root:
            project.save(root)
            self.assertEqual(Project.load(root).scenes[-1].role, "closing")

    def test_roundtrip_and_default_duration(self):
        data = example()
        del data["blocks"][0]["duration_seconds"]
        project = import_content(data, None, None)
        for scene in (project.scenes[0], project.scenes[-1]):
            clips = [c for c in project.clips if c.scene_id == scene.id]
            self.assertEqual([c.kind for c in clips], ["image"])
            self.assertEqual(clips[0].end - clips[0].start, CURTAIN_FRAMES)
        exported = export_content(project)
        restored = import_content(json.loads(json.dumps(exported)), None, None)
        self.assertEqual([s.role for s in restored.scenes], [s.role for s in project.scenes])
        self.assertEqual([(c.kind, c.start, c.end) for c in restored.clips],
                         [(c.kind, c.start, c.end) for c in project.clips])

    def test_invalid_roles_and_narrated_curtains_are_rejected(self):
        for changes in ({"role": "unknown"}, {"role": None}, {"visual_only": False},
                        {"script": "No debe narrarse"}):
            with self.subTest(changes=changes):
                data = example()
                data["blocks"][0].update(changes)
                with self.assertRaises(ValueError):
                    import_content(data, None, None)
        data = example()
        data["version"] = 1
        with self.assertRaisesRegex(ValueError, "Versión"):
            import_content(data, None, None)
