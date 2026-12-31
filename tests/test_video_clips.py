from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from video_studio.clip_splitting import split_clips
from video_studio.project import Project, Scene
from video_studio.project_files import read_archive, write_archive, editor_state
from video_studio.render import probe, render_timeline
from video_studio.timeline import Clip, validate_clips
from video_studio.video_clips import insert_video, dissolve_key, dissolve_enabled


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg no disponible")
class VideoClipTests(unittest.TestCase):
    def make_video(self, path, audio=True):
        args = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=160x90:rate=30"]
        if audio:
            args += ["-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000", "-c:a", "aac"]
        subprocess.run(args + ["-t", "1", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(path)], check=True)

    def test_insert_split_archive_and_render(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "source.mp4"
            self.make_video(source)
            work = root / "work"
            work.mkdir()
            project = Project("Vídeo", clips=[])
            scene, video = insert_video(project, work, source, 200)
            self.assertEqual((video.start, video.end), (0, 30))
            self.assertTrue(scene.video_has_audio)
            audio = next(c for c in project.clips if c.kind == "video_audio")
            project.video_audio_controls[audio.id] = {"enabled": True, "volume": 0.5}
            split_clips(project, [video.id], 12)
            videos = sorted((c for c in project.clips if c.kind == "video"), key=lambda c: c.start)
            self.assertEqual([(c.start, c.end, c.offset) for c in videos], [(0, 12, 0), (12, 30, 12)])
            audios = [c for c in project.clips if c.kind == "video_audio"]
            self.assertEqual(project.video_audio_controls[audios[1].id]["volume"], 0.5)
            project.dissolves[dissolve_key(*videos)] = False
            self.assertFalse(dissolve_enabled(project, *videos))
            validate_clips(project)
            archive = root / "project.zip"
            write_archive(project, work, editor_state(project), archive)
            restored, folder, _ = read_archive(archive, root)
            self.assertEqual(restored.clips, project.clips)
            output = render_timeline(restored, folder, root / "out.mp4", preview=True)
            streams = probe(output)["streams"]
            self.assertTrue(any(s["codec_type"] == "audio" for s in streams))
            self.assertTrue(any(s["codec_type"] == "video" for s in streams))

    def test_silent_video_insertion_pushes_only_when_needed(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "silent.mp4"
            self.make_video(source, False)
            project = Project("Vídeo", clips=[])
            scene, first = insert_video(project, root / "work", source, 0)
            _, second = insert_video(project, root / "work", source, 10)
            self.assertEqual((second.start, second.end), (0, 30))
            first = next(c for c in project.clips if c.id == first.id)
            self.assertEqual(first.start, 30)
            self.assertFalse(scene.video_has_audio)
            self.assertEqual(len([c for c in project.clips if c.kind == "video_audio"]), 2)
            render_timeline(project, root / "work", root / "out.mp4", preview=True)


class SplitTests(unittest.TestCase):
    def test_split_music_and_linked_scene(self):
        scene = Scene(id="scene", script="Texto")
        project = Project("Prueba", scenes=[scene], clips=[
            Clip("image", scene.id, "image", 0, 30),
            Clip("voice", scene.id, "audio", 0, 30),
            Clip("music", "", "music", 0, 30)], music={"file": "music.wav"})
        split_clips(project, ["image", "music"], 10)
        self.assertEqual(len([c for c in project.clips if c.kind == "music"]), 2)
        self.assertEqual(len([c for c in project.clips if c.kind == "audio"]), 2)
        validate_clips(project)

class FragmentNarrationTests(unittest.TestCase):
    def test_fragment_requires_its_original_source_interval(self):
        from video_studio.narration import validate_fragment_narration
        scene = Scene(id="fragment", split_fragment=True)
        clips = [Clip("voice", scene.id, "audio", 50, 70, offset=10)]
        validate_fragment_narration(scene, clips, 1.0)
        with self.assertRaises(ValueError):
            validate_fragment_narration(scene, clips, 0.9)

@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg no disponible")
class LinkedInsertionTests(unittest.TestCase):
    def test_insertion_preserves_remaining_block_links(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "source.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
                            "color=red:size=160x90:rate=30", "-t", "1", "-c:v", "libx264",
                            str(source)], check=True)
            scenes = [Scene(id=key) for key in ("a", "b", "c")]
            clips = [Clip(f"{s.id}{kind}", s.id, kind, i * 30, (i + 1) * 30)
                     for i, s in enumerate(scenes) for kind in ("image", "audio")]
            project = Project("Prueba", scenes=scenes, clips=clips, block_links=[["a", "b"], ["b", "c"]])
            insert_video(project, root, source, 35)
            self.assertEqual(project.block_links, [["b", "c"]])
            self.assertEqual(next(c for c in project.clips if c.id == "bimage").start, 60)
            self.assertEqual(next(c for c in project.clips if c.id == "caudio").start, 90)

class SplitBoundaryTests(unittest.TestCase):
    def test_split_keeps_link_to_following_block(self):
        a, b = Scene(id="a"), Scene(id="b")
        project = Project("Prueba", scenes=[a, b], clips=[
            Clip("ai", "a", "image", 0, 30), Clip("av", "a", "audio", 0, 30),
            Clip("bi", "b", "image", 30, 60), Clip("bv", "b", "audio", 30, 60)],
            block_links=[["a", "b"]])
        split_clips(project, ["ai"], 10)
        right = next(c.scene_id for c in project.clips if c.kind == "image" and c.start == 10)
        self.assertEqual(project.block_links, [[right, "b"]])

@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg no disponible")
class VideoRenderTests(unittest.TestCase):
    def test_audio_only_renders_black_and_split_music(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
                            "sine=frequency=440:sample_rate=48000", "-t", "1", str(root / "music.wav")], check=True)
            project = Project("Audio", clips=[Clip("music", "", "music", 0, 30)],
                              music={"file": "music.wav"})
            split_clips(project, ["music"], 12)
            output = render_timeline(project, root, root / "audio.mp4", preview=True)
            self.assertTrue(any(s["codec_type"] == "audio" for s in probe(output)["streams"]))
            frame = subprocess.check_output(["ffmpeg", "-v", "error", "-ss", "0.5", "-i", str(output),
                                             "-frames:v", "1", "-vf", "scale=1:1", "-pix_fmt", "rgb24",
                                             "-f", "rawvideo", "-"])
            self.assertLess(max(frame), 8)

    def test_dissolve_setting_survives_reopen(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for color in ("red", "blue"):
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
                                f"color={color}:size=160x90:rate=30", "-t", "1", "-c:v", "libx264",
                                str(root / f"{color}.mp4")], check=True)
            project = Project("Disolución", clips=[])
            insert_video(project, root, root / "red.mp4", 0)
            insert_video(project, root, root / "blue.mp4", 100)
            visuals = sorted((c for c in project.clips if c.kind == "video"), key=lambda c: c.start)
            project.dissolves[dissolve_key(*visuals)] = False
            project.save(root)
            restored = Project.load(root)
            self.assertFalse(dissolve_enabled(restored, *visuals))
            output = render_timeline(restored, root, root / "cut.mp4", preview=True)
            self.assertTrue(output.is_file())
            restored.dissolves.clear()
            faded = render_timeline(restored, root, root / "fade.mp4", preview=True)
            def pixel(path):
                return subprocess.check_output(["ffmpeg", "-v", "error", "-ss", "1.1", "-i", str(path),
                                                "-frames:v", "1", "-vf", "scale=1:1",
                                                "-pix_fmt", "rgb24", "-f", "rawvideo", "-"])
            self.assertNotEqual(pixel(output), pixel(faded))


class SubtitleSplitTests(unittest.TestCase):
    def test_shifted_subtitle_splits_voice_at_source_time(self):
        scene = Scene(id="scene", script="Una frase", audio="voice.wav",
                      narration={"duration_seconds": 2}, subtitle_cues=[{"start": 0, "end": 60, "text": "Una frase"}])
        project = Project("Subtítulos", scenes=[scene],
                          clips=[Clip("voice", scene.id, "audio", 10, 70, subtitle_shift=20,
                                      subtitle_linked=False)])
        split_clips(project, ["subtitle:voice"], 45)
        voices = sorted((c for c in project.clips if c.kind == "audio"), key=lambda c: c.start)
        self.assertEqual([(c.start, c.end, c.offset) for c in voices], [(10, 25, 0), (25, 70, 15)])
        right_scene = next(s for s in project.scenes if s.id == voices[1].scene_id)
        right_scene.subtitle_cues[0]["text"] = "Cambio"
        self.assertEqual(scene.subtitle_cues[0]["text"], "Una")
        self.assertEqual(right_scene.subtitle_cues[0]["text"], "Cambio")

class SplitExceptionTests(unittest.TestCase):
    def test_link_outside_cut_remains_unchanged(self):
        scene = Scene(id="scene")
        project = Project("Prueba", scenes=[scene], clips=[
            Clip("image", scene.id, "image", 0, 30), Clip("voice", scene.id, "audio", 40, 70)])
        skipped = split_clips(project, ["image"], 15)
        self.assertIn("voice", skipped)
        self.assertEqual(next(c for c in project.clips if c.id == "voice").start, 40)

    def test_insertion_failure_does_not_change_project(self):
        from unittest.mock import patch
        from copy import deepcopy
        project = Project("Prueba", scenes=[Scene(id="a")],
                          clips=[Clip("image", "a", "image", 0, 30)])
        before = deepcopy(project)
        with patch("video_studio.video_clips.inspect_video", return_value=(30, False)), \
             patch("video_studio.video_clips.solve", side_effect=ValueError("Conflicto")):
            with self.assertRaises(ValueError):
                insert_video(project, ".", "unused.mp4", 0)
        self.assertEqual(project, before)


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg no disponible")
class VideoAudioTests(unittest.TestCase):
    def test_track_and_clip_volume_multiply_and_mute(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            VideoClipTests().make_video(root / "source.mp4")
            project = Project("Audio", clips=[])
            insert_video(project, root, root / "source.mp4", 0)
            audio = next(c for c in project.clips if c.kind == "video_audio")
            def amplitude(name):
                output = render_timeline(project, root, root / (name + ".mp4"), preview=True)
                samples = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(output),
                                                   "-vn", "-ac", "1", "-f", "s16le", "-"])
                import struct
                return max(abs(v[0]) for v in struct.iter_unpack("<h", samples))
            full = amplitude("full")
            project.video_volume = 0.5
            project.video_audio_controls[audio.id] = {"volume": 0.5}
            quarter = amplitude("quarter")
            self.assertGreater(full, 100)
            self.assertTrue(0.15 < quarter / full < 0.35)
            project.video_enabled = False
            self.assertLess(amplitude("muted"), 5)

class MusicFragmentTests(unittest.TestCase):
    def test_deleting_one_fragment_keeps_music_source(self):
        from video_studio.timeline import delete_clips
        project = Project("Música", clips=[Clip("music", "", "music", 0, 60)], music={"file": "track.wav"})
        split_clips(project, ["music"], 20)
        delete_clips(project, ["music"])
        self.assertEqual(project.music["file"], "track.wav")
        validate_clips(project)
