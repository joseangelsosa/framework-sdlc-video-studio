from pathlib import Path
import tempfile
import unittest

from video_studio.content import export_content, import_content
from video_studio.image_track import CURTAIN_FRAMES, add_curtain, curtain_position
from video_studio.project import Project, validate
from video_studio.timeline import Clip, validate_clips
from video_studio.timeline_view import timeline_html, STYLE_AND_SCRIPT
from test_package_import import PNG


class ImageTrackTests(unittest.TestCase):
    def project(self):
        p = Project("Prueba", clips=[])
        for start, end in ((90, 150), (210, 270)):
            s = p.add_scene()
            p.clips.append(Clip(s.id, s.id, "image", start, end))
        return p

    def test_positions(self):
        p = self.project()
        self.assertEqual(curtain_position(p, 30), (0, 90))
        self.assertEqual(curtain_position(p, 165), (150, 210))
        self.assertEqual(curtain_position(p, 110), (270, 270 + CURTAIN_FRAMES))
        self.assertEqual(curtain_position(p, 240), (270, 270 + CURTAIN_FRAMES))
        self.assertEqual(curtain_position(p, 300), (270, 330))
        with self.assertRaises(ValueError):
            curtain_position(p, -1)

    def test_gap_and_final_snap_to_previous_visual(self):
        p = self.project()
        for frame in (150, 151, 180, 209):
            with self.subTest(frame=frame):
                self.assertEqual(curtain_position(p, frame), (150, 210))
        for frame in (270, 271, 400):
            with self.subTest(frame=frame):
                self.assertEqual(curtain_position(p, frame), (270, 270 + CURTAIN_FRAMES))

    def test_manual_start_and_empty_track(self):
        p = self.project()
        p.video_start, p.video_end, p.video_auto = 30, 250, False
        self.assertEqual(curtain_position(p, 40), (30, 90))
        p.clips = []
        self.assertEqual(curtain_position(p, 0), (30, 90))
        self.assertEqual(curtain_position(p, 120), (120, 180))

    def test_persistence_and_contract_without_voice(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Project("Prueba", clips=[])
            p.video_start, p.video_end, p.video_auto = 0, 30, False
            scene, clip = add_curtain(p, directory, 0, "inicio.png", PNG)
            self.assertEqual(p.video_end, 60)
            self.assertTrue(scene.visual_only)
            self.assertFalse(scene.linked)
            self.assertTrue((Path(directory) / scene.image).is_file())
            self.assertEqual([c.kind for c in p.clips], ["image"])
            validate_clips(p)
            self.assertEqual(validate(p, directory), [])
            p.save(directory)
            restored = Project.load(directory)
            self.assertTrue(restored.scenes[0].visual_only)
            exported = export_content(restored)
            imported = import_content(exported, None, None)
            self.assertTrue(imported.scenes[0].visual_only)
            self.assertEqual([c.kind for c in imported.clips], ["image"])
            self.assertIn("Cortinilla", timeline_html(restored, None))

    def test_invalid_file_leaves_project_unchanged(self):
        with tempfile.TemporaryDirectory() as directory:
            p = self.project()
            before = len(p.scenes), len(p.clips)
            for name, data in (("bad.png", b"invalid"), ("bad.exe", PNG), ("empty.jpg", b"")):
                with self.assertRaises(ValueError):
                    add_curtain(p, directory, 0, name, data)
                self.assertEqual((len(p.scenes), len(p.clips)), before)
            self.assertFalse((Path(directory) / "assets").exists())

    def test_drop_controls_are_present(self):
        html = timeline_html(self.project(), None, upload_token="abc")
        self.assertIn('data-kind="image"', html)
        self.assertIn('data-upload-token="abc"', html)
        self.assertIn('data-action="image_upload"', html)
        self.assertIn("data-upload-url", timeline_html(self.project(), None, upload_url="/upload"))
        self.assertIn("addEventListener('drop'", STYLE_AND_SCRIPT)
