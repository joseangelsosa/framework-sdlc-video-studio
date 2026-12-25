"""Plan temporal y transporte del visor en vivo."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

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

    def test_resource_cannot_escape_project(self):
        self.project.scenes[0].image = "../outside.png"
        self.assertIsNone(self.plan()["visual"][0]["url"])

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
            self.assertEqual(audio.suffix, ".m4a")
            self.assertEqual(run.call_count, 2)
        with self.assertRaises(ValueError):
            prepare_media(self.project, self.root, "image", "ffmpeg")

    @unittest.skipUnless(shutil.which("node"), "Node no disponible para probar el transporte")
    def test_browser_transport(self):
        root = Path(__file__).resolve().parents[1]
        subprocess.run(["node", str(root / "tests/live_preview_transport.js"),
                        str(root / "video_studio/live_preview.js")], check=True, timeout=15)
