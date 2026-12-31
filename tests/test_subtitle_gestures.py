"""División y unión de frases del montaje."""
from pathlib import Path
import tempfile
import unittest

from video_studio.clip_splitting import split_clips
from video_studio.project import Project, Scene
from video_studio.subtitles import (Cue, display_cues, join_display_cues, split_display_cue,
                                    timeline_cues, validate_display, place_display_cue, place_display_group)
from video_studio.timeline import Clip, subtitle_clips, validate_clips


class SubtitleGestureTests(unittest.TestCase):
    def make_project(self):
        scene = Scene(id="scene", script="Una frase completa aquí", audio="voice.wav",
                      narration={"duration_seconds": 4},
                      subtitle_cues=[{"start": 0, "end": 120, "text": "Una frase completa aquí"}])
        return Project("Prueba", scenes=[scene], clips=[Clip("voice", scene.id, "audio", 0, 120)])

    def test_split_and_join_phrase_preserves_text_and_interval(self):
        project = self.make_project()
        split_display_cue(project, "subtitle:voice", 0, 60)
        rows = display_cues(project)
        self.assertEqual([(r["start"], r["end"]) for r in rows], [(0, 60), (60, 120)])
        self.assertEqual([r["text"] for r in rows], ["Una frase", "completa aquí"])
        join_display_cues(project, rows[1]["id"], rows[1]["index"])
        self.assertEqual(timeline_cues(project), [Cue(0, 120, "Una frase completa aquí")])

    def test_split_word_rejoins_without_inserting_space(self):
        project = self.make_project()
        project.scenes[0].subtitle_cues[0]["text"] = "palabra"
        split_display_cue(project, "subtitle:voice", 0, 60)
        join_display_cues(project, "subtitle:voice", 1)
        self.assertEqual(display_cues(project)[0]["text"], "palabra")

    def test_voice_split_and_cross_scene_join_roundtrip(self):
        project = self.make_project()
        split_clips(project, ["voice"], 60)
        rows = display_cues(project)
        self.assertEqual([r["text"] for r in rows], ["Una frase", "completa aquí"])
        join_display_cues(project, rows[1]["id"], rows[1]["index"])
        validate_clips(project)
        self.assertEqual(timeline_cues(project), [Cue(0, 120, "Una frase completa aquí")])
        self.assertEqual(len(display_cues(project)), 1)
        with tempfile.TemporaryDirectory() as folder:
            project.save(folder)
            restored = Project.load(folder)
            self.assertEqual(timeline_cues(restored), timeline_cues(project))
            self.assertEqual(display_cues(restored), display_cues(project))
        split_display_cue(project, display_cues(project)[0]["id"], 0, 60)
        self.assertEqual([r["text"] for r in display_cues(project)], ["Una frase", "completa aquí"])
        validate_display(project)

    def test_join_independent_scenes_and_reject_overlap(self):
        a = Scene(id="a", script="Primero", audio="a.wav", narration={"duration_seconds": 2},
                  subtitle_cues=[{"start": 0, "end": 50, "text": "Primero"}])
        b = Scene(id="b", script="segundo", audio="b.wav", narration={"duration_seconds": 2},
                  subtitle_cues=[{"start": 0, "end": 60, "text": "segundo"}])
        project = Project("Prueba", scenes=[a, b], clips=[Clip("a1", "a", "audio", 0, 60),
                                                         Clip("b1", "b", "audio", 60, 120)])
        join_display_cues(project, "subtitle:b1", 0)
        self.assertEqual(timeline_cues(project), [Cue(0, 120, "Primero segundo")])
        self.assertEqual(b.subtitle_cues, [])
        with self.assertRaises(ValueError):
            join_display_cues(project, "subtitle:a1", 0)
        validate_display(project)

    def test_unlinked_phrase_moves_outside_voice_and_roundtrips(self):
        from video_studio.video_range import montage_end, current_bounds
        project = self.make_project()
        project.clips[0].subtitle_linked = False
        voice = (project.clips[0].start, project.clips[0].end)
        place_display_cue(project, "subtitle:voice", 0, 150, 270)
        self.assertEqual((project.clips[0].start, project.clips[0].end), voice)
        self.assertEqual(timeline_cues(project), [Cue(150, 270, "Una frase completa aquí")])
        self.assertEqual(montage_end(project), 270)
        self.assertEqual(current_bounds(project), (0, 270))
        with tempfile.TemporaryDirectory() as folder:
            project.save(folder)
            restored = Project.load(folder)
            self.assertEqual(display_cues(restored), display_cues(project))
        split_display_cue(project, "subtitle:voice", 0, 210)
        rows = display_cues(project)
        self.assertEqual([(r["start"], r["end"]) for r in rows], [(150, 210), (210, 270)])
        self.assertEqual([r["text"] for r in rows], ["Una frase", "completa aquí"])
        join_display_cues(project, rows[1]["id"], rows[1]["index"])
        self.assertEqual(timeline_cues(project), [Cue(150, 270, "Una frase completa aquí")])

    def test_linked_and_overlapping_moves_are_rejected(self):
        project = self.make_project()
        with self.assertRaises(ValueError):
            place_display_cue(project, "subtitle:voice", 0, 150, 270)
        project.clips[0].subtitle_linked = False
        split_display_cue(project, "subtitle:voice", 0, 60)
        with self.assertRaises(ValueError):
            place_display_cue(project, "subtitle:voice", 1, 10, 70)

    def test_legacy_split_join_does_not_duplicate_source_text(self):
        a = Scene(id="a", script="Una frase", audio="same.wav", split_fragment=True,
                  narration={"duration_seconds": 4},
                  subtitle_cues=[{"start": 0, "end": 120, "text": "Una frase"}])
        b = Scene(id="b", script="Una frase", audio="same.wav", split_fragment=True,
                  narration={"duration_seconds": 4},
                  subtitle_cues=[{"start": 0, "end": 120, "text": "Una frase"}])
        project = Project("Antiguo", scenes=[a, b], clips=[
            Clip("a1", "a", "audio", 0, 60), Clip("b1", "b", "audio", 60, 120, offset=60)])
        join_display_cues(project, "subtitle:b1", 0)
        self.assertEqual(timeline_cues(project), [Cue(0, 120, "Una frase")])

    def test_unlinked_group_moves_all_phrases_without_voice(self):
        project = self.make_project()
        project.clips[0].subtitle_linked = False
        split_display_cue(project, "subtitle:voice", 0, 60)
        before = display_cues(project)
        place_display_group(project, "subtitle:voice", 90)
        after = display_cues(project)
        self.assertEqual([(r["start"]+90, r["end"]+90, r["text"]) for r in before],
                         [(r["start"], r["end"], r["text"]) for r in after])
        self.assertEqual((project.clips[0].start, project.clips[0].end), (0, 120))
        self.assertEqual([c.text for c in timeline_cues(project)], ["Una frase", "completa aquí"])
        project.clips[0].subtitle_linked = True
        with self.assertRaises(ValueError):
            place_display_group(project, "subtitle:voice", 1)

    def test_equal_text_in_distinct_sources_is_preserved(self):
        a = Scene(id="a", script="Sí", audio="a.wav", narration={"duration_seconds": 1},
                  subtitle_cues=[{"start": 0, "end": 30, "text": "Sí"}])
        b = Scene(id="b", script="Sí", audio="b.wav", narration={"duration_seconds": 1},
                  subtitle_cues=[{"start": 0, "end": 30, "text": "Sí"}])
        project = Project("Prueba", scenes=[a, b], clips=[Clip("a1", "a", "audio", 0, 30),
                                                         Clip("b1", "b", "audio", 30, 60)])
        join_display_cues(project, "subtitle:b1", 0)
        self.assertEqual(timeline_cues(project), [Cue(0, 60, "Sí Sí")])

    def test_repeated_words_survive_every_split_and_join_once(self):
        for frame in range(1, 120):
            with self.subTest(frame=frame):
                project = self.make_project()
                project.scenes[0].subtitle_cues[0]["text"] = "Sí sí, una frase completa aquí"
                split_display_cue(project, "subtitle:voice", 0, frame)
                rows = display_cues(project)
                self.assertEqual(len(rows), 2)
                join_display_cues(project, rows[1]["id"], rows[1]["index"])
                self.assertEqual(display_cues(project)[0]["text"], "Sí sí, una frase completa aquí")

    def test_split_voice_preserves_independent_caption_text(self):
        project = self.make_project()
        project.clips[0].subtitle_linked = False
        place_display_cue(project, "subtitle:voice", 0, 150, 270)
        split_clips(project, ["voice"], 60)
        rows = display_cues(project)
        self.assertEqual([(r["start"], r["end"]) for r in rows], [(150, 210), (210, 270)])
        self.assertEqual(" ".join(r["text"] for r in rows), "Una frase completa aquí")
        validate_display(project)

    @unittest.skipUnless(__import__("shutil").which("ffmpeg") and __import__("shutil").which("ffprobe"),
                         "FFmpeg necesario para exportar")
    def test_export_extends_to_independent_caption(self):
        import subprocess
        import wave
        from PIL import Image
        from video_studio.render import render_timeline
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            scene = Scene(id="scene", script="Texto visible", image="image.png", audio="voice.wav",
                          narration={"duration_seconds": 1},
                          subtitle_cues=[{"start": 0, "end": 30, "text": "Texto visible"}])
            Image.new("RGB", (160, 90), "navy").save(root / scene.image)
            with wave.open(str(root / scene.audio), "wb") as stream:
                stream.setparams((1, 2, 24000, 0, "NONE", "not compressed"))
                stream.writeframes(b"\0\0" * 24000)
            project = Project("Exportación", scenes=[scene], clips=[
                Clip("image", "scene", "image", 0, 30),
                Clip("voice", "scene", "audio", 0, 30, subtitle_linked=False)])
            place_display_cue(project, "subtitle:voice", 0, 30, 60)
            output = render_timeline(project, root, root / "out.mp4", resolution="360p", preview=True)
            data = subprocess.check_output(["ffmpeg", "-v", "error", "-ss", "1.33", "-i", str(output),
                                            "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
            self.assertTrue(data and max(data) > 100, "El subtítulo debe verse después de la voz")

    def test_invalid_split_leaves_text_unchanged(self):
        project = self.make_project()
        before = display_cues(project)
        for frame in (0, 120, -1):
            with self.assertRaises(ValueError):
                split_display_cue(project, "subtitle:voice", 0, frame)
        self.assertEqual(display_cues(project), before)
