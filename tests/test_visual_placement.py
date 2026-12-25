from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from video_studio.image_track import add_curtain, curtain_position
from video_studio.project import Project, Scene
from video_studio.timeline import Clip, move_clips, validate_clips
from video_studio.video_thumbnails import video_thumbnail
from test_package_import import PNG


class VisualPlacementTests(unittest.TestCase):
    def test_move_into_gap_does_not_move_earlier_visuals(self):
        scenes = [Scene(id=k, visual_only=True, linked=False) for k in ("v", "i", "m")]
        p = Project("Prueba", scenes=scenes, clips=[
            Clip("video", "v", "video", 0, 30), Clip("image", "i", "image", 90, 120),
            Clip("moving", "m", "image", 150, 180)])
        move_clips(p, ["moving"], -105)
        self.assertEqual([(c.id, c.start) for c in p.clips], [("video", 0), ("image", 90), ("moving", 45)])
        validate_clips(p)

    def test_collision_pushes_right_with_linked_audio(self):
        scenes = [Scene(id="v", visual_only=True), Scene(id="i"), Scene(id="m", visual_only=True, linked=False)]
        p = Project("Prueba", scenes=scenes, clips=[
            Clip("video", "v", "video", 0, 30), Clip("va", "v", "video_audio", 0, 30),
            Clip("image", "i", "image", 30, 60), Clip("voice", "i", "audio", 30, 60),
            Clip("moving", "m", "image", 90, 120)])
        move_clips(p, ["moving"], -60)
        positions = {c.id: c.start for c in p.clips}
        self.assertEqual(positions, {"video": 0, "va": 0, "image": 60, "voice": 60, "moving": 30})
        validate_clips(p)

    def test_curtain_inserts_at_video_image_boundary(self):
        with tempfile.TemporaryDirectory() as temp:
            scenes = [Scene(id="v", visual_only=True), Scene(id="i")]
            p = Project("Prueba", scenes=scenes, clips=[
                Clip("video", "v", "video", 0, 30), Clip("va", "v", "video_audio", 0, 30),
                Clip("image", "i", "image", 30, 60), Clip("voice", "i", "audio", 30, 60)])
            self.assertEqual(curtain_position(p, 30), (30, 90))
            _, curtain = add_curtain(p, temp, 30, "curtain.png", PNG)
            self.assertEqual((curtain.start, curtain.end), (30, 90))
            self.assertEqual(next(c.start for c in p.clips if c.id == "voice"), 90)
            validate_clips(p)


@unittest.skipUnless(shutil.which("ffmpeg"), "FFmpeg no disponible")
class VideoThumbnailTests(unittest.TestCase):
    def test_each_fragment_uses_its_source_frame(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "source.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
                            "color=red:size=160x90:rate=30:duration=1", "-f", "lavfi", "-i",
                            "color=blue:size=160x90:rate=30:duration=1", "-filter_complex",
                            "[0:v][1:v]concat=n=2:v=1:a=0[v]", "-map", "[v]", "-c:v", "libx264",
                            str(source)], check=True)
            first = video_thumbnail(root, "source.mp4", 0, "ffmpeg")
            second = video_thumbnail(root, "source.mp4", 35, "ffmpeg")
            self.assertNotEqual(first.read_bytes(), second.read_bytes())
            self.assertEqual(first, video_thumbnail(root, "source.mp4", 0, "ffmpeg"))
            self.assertIsNone(video_thumbnail(root, "missing.mp4", 0, "ffmpeg"))

@unittest.skipUnless(shutil.which("node"), "Node no disponible")
class BrowserPlacementTests(unittest.TestCase):
    def test_browser_and_server_agree_on_reordering(self):
        import json
        root = Path(__file__).resolve().parents[1]
        scenes = [Scene(id=k, visual_only=True, linked=False) for k in ("v", "i", "m")]
        project = Project("Prueba", scenes=scenes, clips=[
            Clip("video", "v", "video", 0, 30), Clip("image", "i", "image", 30, 60),
            Clip("moving", "m", "image", 90, 120)])
        layout = {"clips": [{"id": c.id, "scene": c.scene_id, "kind": c.kind, "start": c.start,
                             "end": c.end, "offset": c.offset, "vertical": False}
                            for c in project.clips], "links": []}
        script = """global.window={}; require(process.argv[1]);
        const l=JSON.parse(process.argv[2]);
        console.log(JSON.stringify(window.videoStudioRipple.plan(l,'move',['moving'],'moving',-60).clips));"""
        result = json.loads(subprocess.check_output(["node", "-e", script, str(root / "video_studio/timeline_ripple.js"),
                                                     json.dumps(layout)], text=True))
        move_clips(project, ["moving"], -60)
        self.assertEqual({c["id"]: (c["start"], c["end"]) for c in result},
                         {c.id: (c.start, c.end) for c in project.clips})
