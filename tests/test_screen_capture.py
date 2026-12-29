import base64
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from video_studio.project import Project, Scene
from video_studio.screen_capture import insert_capture_image, normalize_capture
from video_studio.timeline import Clip, validate_clips
from video_studio.video_clips import capture_position, insert_video
from video_studio.render import probe


PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII=")


class ScreenCaptureTests(unittest.TestCase):
    def project(self):
        scenes = [Scene(id="a", linked=True), Scene(id="b", linked=True)]
        return Project("Capturas", scenes=scenes, clips=[
            Clip("ai", "a", "image", 0, 60), Clip("av", "a", "audio", 0, 60),
            Clip("bi", "b", "image", 90, 150), Clip("bv", "b", "audio", 90, 150)])

    def test_position_in_gap_and_nearest_edge(self):
        p = self.project()
        self.assertEqual([capture_position(p, f) for f in (0, 10, 45, 60, 75, 120, 180)],
                         [0, 0, 60, 60, 75, 90, 180])
        for frame in (-1, True, 30 * 86400 + 1):
            with self.assertRaises(ValueError):
                capture_position(p, frame)

    def test_image_inserts_at_gap_and_moves_linked_clips(self):
        with tempfile.TemporaryDirectory() as root:
            p = self.project()
            scene, clip = insert_capture_image(p, root, 75, PNG)
            self.assertEqual((clip.start, clip.end), (75, 135))
            self.assertFalse(scene.linked)
            self.assertEqual((Path(root) / scene.image).read_bytes(), PNG)
            self.assertEqual([(c.start, c.end) for c in p.clips if c.id in ("bi", "bv")],
                             [(135, 195), (135, 195)])
            validate_clips(p)

    def test_invalid_or_failed_storage_preserves_project(self):
        from copy import deepcopy
        with tempfile.TemporaryDirectory() as root:
            p = self.project()
            before = deepcopy(p)
            with self.assertRaises(ValueError):
                insert_capture_image(p, root, 30, b"not png")
            with patch("video_studio.screen_capture.store_asset", side_effect=OSError("disk")):
                with self.assertRaises(OSError):
                    insert_capture_image(p, root, 30, PNG)
            self.assertEqual(p, before)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg no disponible")
    def test_video_normalization_and_capture_position(self):
        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            source, normalized = root / "input.mkv", root / "capture.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
                            "testsrc2=size=160x90:rate=15", "-f", "lavfi", "-i",
                            "sine=frequency=440", "-t", "1", "-c:v", "libx264",
                            "-c:a", "aac", str(source)], check=True)
            normalize_capture(source, normalized, "ffmpeg")
            streams = probe(normalized)["streams"]
            self.assertEqual([s["codec_type"] for s in streams], ["video"])
            p = self.project()
            scene, clip = insert_video(p, root / "work", normalized, 75, capture=True)
            self.assertEqual((clip.start, clip.end), (75, 105))
            self.assertFalse(scene.video_has_audio)
            validate_clips(p)


class BrowserCaptureTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "Node no disponible")
    def test_browser_capture_flow(self):
        root = Path(__file__).resolve().parents[1]
        subprocess.run(["node", "tests/screen_capture_browser.js"], cwd=root, check=True)
