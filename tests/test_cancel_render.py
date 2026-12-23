from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from threading import Event
import time
import unittest
from unittest.mock import patch

from video_studio.operation_progress import RenderCancellation, RenderCancelled
from video_studio.project import Project, Scene
from video_studio.render import render_timeline, run, run_encoding
from video_studio.subtitles import Cue, write_sequence
from video_studio.timeline import Clip
from test_render_integration import png


class CancelRenderTests(unittest.TestCase):
    def test_cancel_before_launch_and_repeated_request(self):
        control = RenderCancellation()
        self.assertTrue(control.request())
        self.assertFalse(control.request())
        with patch("video_studio.render.subprocess.Popen") as popen:
            with self.assertRaises(RenderCancelled):
                run([sys.executable, "-c", "print('not started')"], cancellation=control)
            with self.assertRaises(RenderCancelled):
                run_encoding(["ffmpeg", "-v", "error"], None, 1, lambda _: None, control)
            popen.assert_not_called()

    def test_registration_after_cancel_stops_child(self):
        control = RenderCancellation()
        control.request()
        with subprocess.Popen([sys.executable, "-c", "import time; time.sleep(20)"]) as process:
            with self.assertRaises(RenderCancelled), control.track(process):
                process.wait(timeout=3)
            self.assertNotEqual(process.returncode, 0)

    def test_cancel_plain_subprocess_without_progress(self):
        with tempfile.TemporaryDirectory() as directory, ThreadPoolExecutor(max_workers=1) as pool:
            marker = Path(directory) / "started"
            control = RenderCancellation()
            script = "from pathlib import Path; import sys,time; Path(sys.argv[1]).touch(); time.sleep(20)"
            worker = pool.submit(run, [sys.executable, "-c", script, str(marker)], None, control)
            try:
                for _ in range(100):
                    if marker.is_file():
                        break
                    time.sleep(.025)
                self.assertTrue(marker.is_file())
                self.assertTrue(control.request())
                with self.assertRaises(RenderCancelled):
                    worker.result(timeout=3)
            finally:
                control.request()

    @unittest.skipUnless(shutil.which("ffmpeg"), "FFmpeg no disponible")
    def test_cancel_active_ffmpeg_with_progress(self):
        with tempfile.TemporaryDirectory() as directory, ThreadPoolExecutor(max_workers=1) as pool:
            started = Event()
            control = RenderCancellation()
            worker = pool.submit(run_encoding, ["ffmpeg", "-v", "error", "-y", "-re", "-f", "lavfi", "-i",
                                                "color=black:s=64x64:r=10", "-t", "20",
                                                str(Path(directory) / "partial.mp4")], directory, 20,
                                 lambda _: started.set(), control)
            try:
                self.assertTrue(started.wait(timeout=5))
                self.assertTrue(control.request())
                with self.assertRaises(RenderCancelled):
                    worker.result(timeout=3)
            finally:
                control.request()

    def test_cancel_during_subtitle_preparation(self):
        with tempfile.TemporaryDirectory() as directory:
            control = RenderCancellation()
            with patch("video_studio.subtitle_image.render_subtitle", side_effect=lambda *a: control.request()) as render:
                with self.assertRaises(RenderCancelled):
                    write_sequence([Cue(0, 10, "Uno"), Cue(10, 20, "Dos")], 30, 64, 64, 4.5,
                                   directory, cancellation=control)
                self.assertEqual(render.call_count, 1)
                self.assertFalse((Path(directory) / "subtitles.txt").exists())

    def test_atomic_completion_and_cancel(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target, result = root / "saved.mp4", root / "result.mp4"
            target.write_bytes(b"previous")
            result.write_bytes(b"new")
            cancelled = RenderCancellation()
            cancelled.request()
            with self.assertRaises(RenderCancelled):
                cancelled.publish(result, target)
            self.assertEqual(target.read_bytes(), b"previous")
            success = RenderCancellation()
            success.publish(result, target)
            self.assertTrue(success.published)
            self.assertFalse(success.request())
            self.assertEqual(target.read_bytes(), b"new")

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg y FFprobe no disponibles")
    def test_full_render_cancellation_cleans_work_and_allows_retry(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            png(root / "image.png", (60, 110, 180))
            project = Project("Cancelar", scenes=[Scene(id="A", visual_only=True, image="image.png")],
                              clips=[Clip("image", "A", "image", 0, 90)])
            for preview in (True, False):
                with self.subTest(preview=preview):
                    target = root / f"previous-{preview}.mp4"
                    target.write_bytes(b"previous completed output")
                    control = RenderCancellation()
                    with self.assertRaises(RenderCancelled):
                        render_timeline(project, root, target, preview=preview, resolution="360p",
                                        progress=lambda value, message: control.request(), cancellation=control)
                    self.assertEqual(target.read_bytes(), b"previous completed output")
                    self.assertFalse(list(root.glob(".render-*")))
                    retry = RenderCancellation()
                    render_timeline(project, root, target, preview=preview, resolution="360p", cancellation=retry)
                    self.assertTrue(retry.published)
                    self.assertGreater(target.stat().st_size, 100)
                    self.assertFalse(list(root.glob(".render-*")))
