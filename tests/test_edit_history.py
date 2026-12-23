import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch

from video_studio.edit_history import EditHistory
from video_studio import music
from video_studio.project import Project
from video_studio.timeline import append_scene, delete_clips, validate_clips
from video_studio.ripple import validate_links
from video_studio.render import validate_media
from video_studio.timeline_view import STYLE_AND_SCRIPT


class EditHistoryTests(unittest.TestCase):
    def setUp(self):
        self.project = Project("Prueba", clips=[])
        for _ in range(3):
            append_scene(self.project, self.project.add_scene())
        self.history = EditHistory()
        self.history.reset(self.project)

    def test_delete_linked_clip_preserves_other_times_and_restores_links(self):
        p = self.project
        image = p.clips[2]
        remaining = [(c.id, c.start, c.end) for c in p.clips if c.id != image.id]
        self.assertTrue(delete_clips(p, [image.id]))
        validate_clips(p)
        validate_links(p)
        self.assertEqual(remaining, [(c.id, c.start, c.end) for c in p.clips])
        self.history.record(p, "Eliminar")
        self.assertTrue(self.history.undo(p))
        validate_links(p)
        self.assertIn(image.id, [c.id for c in p.clips])
        self.assertTrue(self.history.redo(p))
        self.assertEqual(remaining, [(c.id, c.start, c.end) for c in p.clips])

    def test_limit_branch_and_reset(self):
        p = self.project
        for i in range(12):
            p.title = str(i)
            self.history.record(p, "Editar")
        self.assertEqual(len(self.history.actions), 10)
        self.history.restore(p, 0)
        self.assertEqual(p.title, "1")
        self.assertFalse(self.history.undo(p))
        self.history.redo(p)
        p.title = "Nueva"
        self.history.record(p, "Editar")
        self.assertFalse(self.history.redo(p))
        self.history.reset(p)
        self.assertEqual(self.history.actions, [])

    def test_playhead_does_not_create_action(self):
        self.project.playhead_frame = 42
        self.assertFalse(self.history.record(self.project, "Cursor"))

    def test_music_default_and_delete(self):
        p = self.project
        self.assertEqual(music.DEFAULT_TRACK, "642002")
        self.assertIn("642002", music.CATALOG[music.DEFAULT_TRACK]["page"])
        music.set_music(p, {"file": "assets/music/a.mp3", "source": music.track_page(music.DEFAULT_TRACK)})
        clip = next(c for c in p.clips if c.kind == "music")
        self.history.record(p, "Música")
        delete_clips(p, [clip.id])
        self.history.record(p, "Eliminar música")
        self.assertEqual(p.music, {})
        self.history.undo(p)
        self.assertEqual(p.music["file"], "assets/music/a.mp3")
        validate_clips(p)

    def test_default_is_copied_locally_and_existing_choice_preserved(self):
        p = self.project
        with tempfile.TemporaryDirectory() as root, patch("video_studio.render.audio_duration", return_value=305):
            music.prepare_default(p, root)
            validate_clips(p)
            self.assertEqual(p.music["source"], music.track_page("642002"))
            self.assertEqual((Path(root) / p.music["file"]).read_bytes(), music.DEFAULT_FILE.read_bytes())
            music.prepare_default(p, root)
            self.assertEqual(sum(c.kind == "music" for c in p.clips), 1)
            p.music = {"file": "assets/music/chosen.mp3", "source": "otra"}
            music.prepare_default(p, root)
            self.assertEqual(p.music["source"], "otra")

    def test_pending_music_blocks_export(self):
        self.project.music = {"pending": True}
        with patch("video_studio.render.validate", side_effect=[[], []]), patch("video_studio.render.probe",
                return_value={"streams": [{"codec_type": "video", "width": 1, "height": 1}]}), \
                patch("video_studio.render.audio_duration", return_value=1):
            errors = validate_media(self.project, ".")
            self.project.music_enabled = False
            self.assertEqual(validate_media(self.project, "."), [])
        self.assertIn("pendiente", errors[0])

    def test_missing_default_preserves_project(self):
        with tempfile.TemporaryDirectory() as root:
            missing = Path(root) / "missing.mp3"
            with patch.object(music, "DEFAULT_FILE", missing), self.assertRaises(FileNotFoundError):
                music.prepare_default(self.project, root)
            self.assertEqual(self.project.music, {})

    def test_multiple_delete_keeps_remaining_positions(self):
        p = self.project
        removed = {p.clips[0].id, p.clips[3].id}
        expected = [(c.id, c.start, c.end) for c in p.clips if c.id not in removed]
        delete_clips(p, removed)
        self.assertEqual(expected, [(c.id, c.start, c.end) for c in p.clips])
        validate_links(p)

    def test_history_controls_and_scrolling_styles(self):
        for text in ("vs-history", "overflow-y:auto", "vs_delete", "vs_history",
                     "e.ctrlKey || e.metaKey", "'Delete','Backspace'"):
            self.assertIn(text, STYLE_AND_SCRIPT)
