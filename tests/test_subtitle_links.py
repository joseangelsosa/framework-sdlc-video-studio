from dataclasses import asdict
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from video_studio.edit_history import EditHistory
from video_studio.project import Project, Scene
from video_studio.project_files import editor_state, read_archive, write_archive
from video_studio.ripple import toggle_subtitle_link, validate_links
from video_studio.subtitles import Cue, timeline_cues
from video_studio.timeline import Clip, delete_clips, edit_clip, editor_clips, move_clips, validate_clips
from video_studio.timeline_view import timeline_html
from video_studio.operation_catalog import describe


def montage():
    scene = Scene(id="A", script="Una frase. Otra frase.", image="image.png", audio="voice.wav",
                  narration={"duration_seconds": 4},
                  subtitle_cues=[asdict(Cue(0, 60, "Una")), asdict(Cue(60, 120, "Otra"))])
    project = Project("Subtítulos", scenes=[scene], clips=[Clip("image", "A", "image", 30, 150),
                                                          Clip("voice", "A", "audio", 30, 150)],
                      subtitles_enabled=True)
    return project


def positions(project):
    return {c.id: (c.start, c.end, c.offset) for c in editor_clips(project)}


class SubtitleLinkTests(unittest.TestCase):
    def test_transitive_movement_and_independent_pair_links(self):
        project = montage()
        move_clips(project, ["subtitle:voice"], 10)
        self.assertEqual(positions(project), {key: (40, 160, 0) for key in ("image", "voice", "subtitle:voice")})
        project.scenes[0].linked = False
        move_clips(project, ["subtitle:voice"], 5)
        self.assertEqual(positions(project)["image"], (40, 160, 0))
        self.assertEqual(positions(project)["voice"], (45, 165, 0))
        self.assertEqual(positions(project)["subtitle:voice"], (45, 165, 0))
        self.assertFalse(toggle_subtitle_link(project, "voice"))
        move_clips(project, ["voice"], 15)
        self.assertEqual(positions(project)["subtitle:voice"], (45, 165, 0))
        self.assertEqual(project.clips[1].subtitle_shift, -15)
        move_clips(project, ["subtitle:voice"], 5)
        self.assertEqual(positions(project)["voice"], (60, 180, 0))
        self.assertEqual(timeline_cues(project)[0], Cue(50, 110, "Una"))

    def test_detached_recuts_keep_source_and_relative_position(self):
        project = montage()
        toggle_subtitle_link(project, "voice")
        move_clips(project, ["subtitle:voice"], 20)
        edit_clip(project, "voice", 45, 150, 15)
        self.assertEqual(positions(project)["image"], (45, 150, 0))
        self.assertEqual(positions(project)["voice"], (45, 150, 15))
        self.assertEqual(positions(project)["subtitle:voice"], (65, 170, 15))
        edit_clip(project, "subtitle:voice", 65, 140, 15)
        self.assertEqual(positions(project)["voice"], (45, 120, 15))
        self.assertEqual(positions(project)["subtitle:voice"], (65, 140, 15))
        self.assertEqual(timeline_cues(project), [Cue(65, 110, "Una"), Cue(110, 140, "Otra")])
        self.assertEqual(project.clips[1].subtitle_shift, 20)
        validate_clips(project)

    def test_reconnect_keeps_shift_and_history_and_delete(self):
        project = montage()
        history = EditHistory()
        history.reset(project)
        toggle_subtitle_link(project, "voice")
        move_clips(project, ["subtitle:voice"], 12)
        history.record(project, "Separar y mover")
        self.assertTrue(toggle_subtitle_link(project, "voice"))
        self.assertEqual(positions(project)["subtitle:voice"], (42, 162, 0))
        history.record(project, "Enlazar")
        history.undo(project)
        self.assertFalse(project.clips[1].subtitle_linked)
        self.assertEqual(project.clips[1].subtitle_shift, 12)
        history.redo(project)
        move_clips(project, ["image"], 4)
        self.assertEqual(positions(project)["subtitle:voice"], (46, 166, 0))
        history.record(project, "Mover")
        self.assertIn("Subtítulos", describe("delete", project, clip_ids=["subtitle:voice"]).text)
        self.assertTrue(delete_clips(project, ["subtitle:voice"]))
        self.assertNotIn("subtitle:voice", positions(project))
        self.assertIn("voice", positions(project))
        self.assertEqual(timeline_cues(project), [])
        history.record(project, "Borrar")
        history.undo(project)
        self.assertIn("subtitle:voice", positions(project))

    def test_archive_roundtrip_and_legacy_defaults(self):
        project = montage()
        toggle_subtitle_link(project, "voice")
        move_clips(project, ["subtitle:voice"], 20)
        with TemporaryDirectory() as directory:
            parent = Path(directory).resolve()
            root = parent / "work"
            root.mkdir()
            (root / "image.png").write_bytes(b"image")
            (root / "voice.wav").write_bytes(b"voice")
            archive = parent / "montaje.zip"
            view = editor_state(project, "A", ["subtitle:voice"])
            write_archive(project, root, view, archive)
            restored, _, selection = read_archive(archive, parent)
            self.assertEqual(selection["selected_ids"], ["subtitle:voice"])
            self.assertEqual(positions(restored), positions(project))
            self.assertFalse(restored.clips[1].subtitle_linked)
            self.assertEqual(timeline_cues(restored), timeline_cues(project))
            data = asdict(project)
            for clip in data["clips"]:
                for key in ("subtitle_linked", "subtitle_shift", "subtitle_removed"):
                    del clip[key]
            legacy = Project.from_data(data)
            self.assertTrue(legacy.clips[1].subtitle_linked)
            self.assertEqual(legacy.clips[1].subtitle_shift, 0)
            self.assertEqual(timeline_cues(legacy)[0], Cue(30, 90, "Una"))

    def test_collision_prevents_overlap_and_negative_start(self):
        project = montage()
        project.scenes.append(Scene(id="B", script="Dos", audio="second.wav", narration={"duration_seconds": 4}))
        project.clips.append(Clip("second", "B", "audio", 170, 290))
        toggle_subtitle_link(project, "voice")
        move_clips(project, ["subtitle:voice"], 35)
        self.assertEqual(positions(project)["subtitle:voice"], (65, 185, 0))
        self.assertEqual(positions(project)["second"], (185, 305, 0))
        self.assertEqual(positions(project)["voice"], (30, 150, 0))
        move_clips(project, ["subtitle:voice"], -200)
        self.assertEqual(positions(project)["subtitle:voice"][0], 0)
        validate_clips(project)
        validate_links(project)

    def test_detached_subtitle_preserves_existing_horizontal_links(self):
        project = montage()
        project.scenes.append(Scene(id="B", script="Dos", audio="second.wav", image="second.png"))
        project.clips.extend([Clip("image2", "B", "image", 150, 270),
                              Clip("voice2", "B", "audio", 150, 270)])
        project.block_links = [["A", "B"]]
        toggle_subtitle_link(project, "voice")
        move_clips(project, ["subtitle:voice"], -10)
        edit_clip(project, "voice", 30, 170, 0)
        self.assertEqual(positions(project)["subtitle:voice"], (20, 160, 0))
        self.assertEqual(positions(project)["voice2"], (170, 290, 0))
        self.assertEqual(positions(project)["subtitle:voice2"], (170, 290, 0))
        move_clips(project, ["voice2"], 5)
        self.assertEqual(positions(project)["voice"], (35, 175, 0))
        self.assertEqual(positions(project)["subtitle:voice"], (20, 160, 0))
        validate_clips(project)
        validate_links(project)

    def test_visible_symbol_and_group(self):
        project = montage()
        markup = timeline_html(project, None)
        self.assertIn('data-id="subtitle:voice"', markup)
        self.assertIn('data-pair="subtitle" data-clip="voice"', markup)
        self.assertIn('title="Romper enlace con los subtítulos"', markup)
        self.assertIn('class="vs-snap-guide"', markup)
        self.assertIn('data-start="60" data-end="120"', markup)
        toggle_subtitle_link(project, "voice")
        self.assertIn('title="Enlazar voz y subtítulos"', timeline_html(project, None))
        project.scenes[0].audio = ""
        self.assertNotIn('data-id="subtitle:voice"', timeline_html(project, None))
        self.assertNotIn('data-pair="subtitle"', timeline_html(project, None))
