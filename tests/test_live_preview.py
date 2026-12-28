"""Plan temporal y transporte del visor en vivo."""
from pathlib import Path
from array import array
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import wave

from video_studio.live_preview import playback_end, playback_plan, prepare_media
from video_studio.project import Project
from video_studio.timeline import Clip
from video_studio.video_clips import dissolve_key


class LivePreviewTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.project = p = Project("Montaje", clips=[], music={"file": "music.wav"})
        a, b = p.add_scene(), p.add_scene()
        a.image, a.audio, a.script = "image.png", "voice.wav", "Una frase."
        a.narration = {"duration_seconds": 4}
        b.video, b.video_has_audio = "video.mov", True
        for name in ("image.png", "voice.wav", "video.mov", "music.wav"):
            (self.root / name).touch()
        p.clips = [Clip("image", a.id, "image", 0, 60),
                   Clip("video", b.id, "video", 60, 120, 30),
                   Clip("voice", a.id, "audio", 30, 150, 15),
                   Clip("video-audio", b.id, "video_audio", 60, 120, 30),
                   Clip("music", "", "music", 0, 180, 10),
                   Clip("last", a.id, "image", 150, 180)]
        p.video_start, p.video_end, p.video_auto = 40, 100, False
        p.voice_volume, p.video_volume, p.music_volume = .6, .5, .2
        p.video_audio_controls = {"video-audio": {"enabled": True, "volume": .4}}

    def plan(self):
        return playback_plan(self.project, self.root, lambda path: "/" + Path(path).name, "session", "revision")

    def test_full_montage_sources_gains_cues_and_fades(self):
        plan = self.plan()
        self.assertEqual((plan["end"], plan["token"], plan["revision"]), (180, "session", "revision"))
        self.assertEqual([(v["id"], v["offset"], v["fade"]) for v in plan["visual"]],
                         [("image", 0, 0), ("video", 30, 15), ("last", 0, 0)])
        self.assertEqual({a["id"]: a["volume"] for a in plan["audio"]},
                         {"voice": .6, "video-audio": .2, "music": .2})
        self.assertEqual(plan["audio"][0]["offset"], 10)
        self.assertTrue(plan["cues"])
        self.assertEqual(plan["cues"][0]["start"], 30)
        self.assertNotIn("start_color", plan)
        self.assertNotIn("video_end", plan)

    def test_disabled_tracks_and_dissolve_and_missing_resource(self):
        p = self.project
        p.dissolves[dissolve_key(p.clips[0], p.clips[1])] = False
        p.music_enabled = p.video_enabled = p.subtitles_enabled = False
        (self.root / "video.mov").unlink()
        plan = self.plan()
        self.assertEqual(plan["visual"][1]["fade"], 0)
        self.assertIsNone(plan["visual"][1]["url"])
        self.assertEqual([a["id"] for a in plan["audio"]], ["voice"])
        self.assertEqual(plan["cues"], [])

    def test_mixed_visual_transitions_with_and_without_video_audio(self):
        plan = self.plan()
        self.assertEqual([v["kind"] for v in plan["visual"]], ["image", "video", "image"])
        video = next(a for a in plan["audio"] if a["kind"] == "video_audio")
        self.assertEqual((video["start"], video["end"], video["offset"], video["volume"]), (60, 120, 30, .2))
        self.project.video_audio_controls["video-audio"]["enabled"] = False
        self.assertFalse(any(a["kind"] == "video_audio" for a in self.plan()["audio"]))
        self.project.video_audio_controls["video-audio"]["enabled"] = True
        self.project.scenes[1].video_has_audio = False
        silent = self.plan()
        self.assertFalse(any(a["kind"] == "video_audio" for a in silent["audio"]))
        self.assertEqual(silent["visual"][1]["kind"], "video")

    def test_resource_cannot_escape_project(self):
        self.project.scenes[0].image = "../outside.png"
        self.assertIsNone(self.plan()["visual"][0]["url"])

    def test_preview_serves_video_byte_ranges(self):
        from fastapi.testclient import TestClient
        from nicegui import app
        from video_studio.ui import preview_route

        path = self.root / "stream.mp4"
        path.write_bytes(b"0123456789")
        url = preview_route(str(path))
        response = TestClient(app).get(url, headers={"Range": "bytes=2-5"})
        self.assertEqual(response.status_code, 206)
        self.assertEqual(response.headers["content-range"], "bytes 2-5/10")
        self.assertEqual(response.content, b"2345")

    def test_end_includes_shifted_subtitles_and_timeline_occupancy(self):
        self.project.clips[2].subtitle_shift = 180
        self.project.music_enabled = False
        self.assertEqual(playback_end(self.project), 330)
        self.assertEqual(self.plan()["end"], 330)
        self.project.subtitles_enabled = False
        self.assertEqual(playback_end(self.project), 180)

    @unittest.skipUnless(shutil.which("node"), "Node no disponible para probar la regla")
    def test_ruler_scrubbing(self):
        from video_studio.timeline_view import STYLE_AND_SCRIPT
        script = STYLE_AND_SCRIPT.rsplit("<script>", 1)[1].split("</script>", 1)[0]
        root = Path(__file__).resolve().parents[1]
        subprocess.run(["node", str(root / "tests/live_preview_ruler.js")],
                       input=script, text=True, check=True, timeout=15)

    def test_prepare_only_requested_media_and_cache(self):
        def fake_run(args):
            Path(args[-1]).touch()
        with patch("video_studio.render.run", side_effect=fake_run) as run:
            first = prepare_media(self.project, self.root, "video", "ffmpeg")
            self.assertEqual(first.suffix, ".mp4")
            self.assertEqual(prepare_media(self.project, self.root, "video", "ffmpeg"), first)
            audio = prepare_media(self.project, self.root, "video-audio", "ffmpeg")
            self.assertEqual(audio.suffix, ".wav")
            self.assertEqual(run.call_count, 2)
        with self.assertRaises(ValueError):
            prepare_media(self.project, self.root, "image", "ffmpeg")

    def test_video_proxy_is_light_and_invalidated_when_source_changes(self):
        def fake_run(args):
            self.assertIn("scale=w='min(960,iw)':h='min(540,ih)':force_original_aspect_ratio=decrease:force_divisible_by=2", args)
            self.assertIn("-an", args)
            Path(args[-1]).write_bytes(b"proxy")
        with patch("video_studio.render.run", side_effect=fake_run) as run:
            first = prepare_media(self.project, self.root, "video", "ffmpeg")
            (self.root / "video.mov").write_bytes(b"changed")
            second = prepare_media(self.project, self.root, "video", "ffmpeg")
        self.assertNotEqual(first, second)
        self.assertEqual(run.call_count, 2)

    @unittest.skipUnless(shutil.which("ffmpeg"), "FFmpeg no disponible")
    def test_video_audio_proxy_contains_only_the_trimmed_interval(self):
        source = self.root / "video.mov"
        subprocess.run(["ffmpeg", "-v", "error", "-y",
                        "-f", "lavfi", "-i", "testsrc2=size=160x90:rate=30:duration=2",
                        "-f", "lavfi", "-i", "sine=frequency=440:duration=1",
                        "-f", "lavfi", "-i", "sine=frequency=880:duration=1",
                        "-filter_complex", "[1:a][2:a]concat=n=2:v=0:a=1[a]",
                        "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-c:a", "aac",
                        str(source)], check=True)
        clip = next(c for c in self.project.clips if c.id == "video-audio")
        clip.end = clip.start + 15
        clip.offset = 30
        later = prepare_media(self.project, self.root, clip.id, "ffmpeg")
        clip.offset = 0
        earlier = prepare_media(self.project, self.root, clip.id, "ffmpeg")
        self.assertNotEqual(later, earlier)
        def crossings(path):
            with wave.open(str(path)) as stream:
                self.assertEqual(stream.getframerate(), 48000)
                self.assertAlmostEqual(stream.getnframes() / 48000, .5, places=2)
                samples = array("h", stream.readframes(stream.getnframes()))[::2]
                return sum(a <= 0 < b for a, b in zip(samples, samples[1:]))
        self.assertGreater(crossings(later), 400)
        self.assertLess(crossings(earlier), 250)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg no disponible")
    def test_video_proxy_contains_only_the_trimmed_interval(self):
        source = self.root / "video.mov"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
                        "testsrc2=size=160x90:rate=30:duration=2", "-f", "lavfi", "-i",
                        "sine=frequency=440:duration=2", "-c:v", "libx264", "-c:a", "aac",
                        str(source)], check=True)
        clip = next(c for c in self.project.clips if c.id == "video")
        clip.offset, clip.end = 30, clip.start + 15
        proxy = prepare_media(self.project, self.root, clip.id, "ffmpeg")
        import json
        info = json.loads(subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(proxy)]))
        self.assertEqual([s["codec_type"] for s in info["streams"]], ["video"])
        self.assertAlmostEqual(float(info["streams"][0]["duration"]), .5, places=1)
        clip.offset = 0
        self.assertNotEqual(prepare_media(self.project, self.root, clip.id, "ffmpeg"), proxy)

    def test_failed_proxy_does_not_leave_partial_cache(self):
        def fail(args):
            Path(args[-1]).write_bytes(b"partial")
            raise RuntimeError("fallo")
        with patch("video_studio.render.run", side_effect=fail):
            with self.assertRaises(RuntimeError):
                prepare_media(self.project, self.root, "video", "ffmpeg")
        self.assertEqual(list((self.root / "preview-media").iterdir()), [])

    @unittest.skipUnless(shutil.which("node"), "Node no disponible para probar el transporte")
    def test_browser_transport(self):
        root = Path(__file__).resolve().parents[1]
        subprocess.run(["node", str(root / "tests/live_preview_transport.js"),
                        str(root / "video_studio/live_preview.js")], check=True, timeout=15)

    @unittest.skipUnless(shutil.which("node"), "Node no disponible para probar la mezcla")
    def test_browser_audio_schedule(self):
        root = Path(__file__).resolve().parents[1]
        subprocess.run(["node", str(root / "tests/live_audio.js"),
                        str(root / "video_studio/live_audio.js")], check=True, timeout=15)

    @unittest.skipUnless(shutil.which("node"), "Node no disponible para probar el reloj")
    def test_browser_audio_clock(self):
        root = Path(__file__).resolve().parents[1]
        subprocess.run(["node", str(root / "tests/live_audio_clock.js"),
                        str(root / "video_studio/live_preview.js")], check=True, timeout=15)

    @unittest.skipUnless(shutil.which("node"), "Node no disponible para probar el audio nativo")
    def test_native_audio_output(self):
        root = Path(__file__).resolve().parents[1]
        subprocess.run(["node", str(root / "tests/native_audio.js"),
                        str(root / "video_studio/native_audio.js")], check=True, timeout=15)
