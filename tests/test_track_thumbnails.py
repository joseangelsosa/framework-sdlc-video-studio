from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from PIL import Image
from video_studio.video_thumbnails import image_thumbnail, video_thumbnail


class TrackThumbnailTests(unittest.TestCase):
    def test_image_is_reduced_and_cached_until_source_changes(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "image.png"
            Image.new("RGB", (1920, 1080), "red").save(source)
            target = image_thumbnail(directory, source.name)
            with Image.open(target) as image:
                self.assertEqual(image.size, (320, 180))
            self.assertEqual(target, image_thumbnail(directory, source.name))
            Image.new("RGB", (640, 480), "blue").save(source)
            self.assertNotEqual(target, image_thumbnail(directory, source.name))

    def test_missing_and_outside_resources(self):
        with TemporaryDirectory() as directory:
            self.assertIsNone(image_thumbnail(directory, "missing.png"))
            with self.assertRaises(ValueError):
                image_thumbnail(directory, "../outside.png")

    def test_video_uses_first_frame_and_reuses_cache(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "video.mp4"
            source.write_bytes(b"video")
            def extract(args, **kwargs):
                self.assertEqual(args[args.index("-ss") + 1], "0.000000000")
                self.assertEqual(args[args.index("-frames:v") + 1], "1")
                Path(args[-1]).write_bytes(b"frame")
            with patch("video_studio.video_thumbnails.subprocess.run", side_effect=extract) as run:
                target = video_thumbnail(directory, source.name, 0, "ffmpeg")
                self.assertEqual(target, video_thumbnail(directory, source.name, 0, "ffmpeg"))
                self.assertEqual(run.call_count, 1)


class TrackAudioTests(unittest.TestCase):
    def test_audio_continues_across_clip_boundary(self):
        import shutil
        import subprocess
        if not shutil.which("node"):
            self.skipTest("Node no disponible")
        subprocess.run(["node", "tests/track_audio_preview.js"], check=True, timeout=15)
