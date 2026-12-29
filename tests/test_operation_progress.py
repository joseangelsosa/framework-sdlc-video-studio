from concurrent.futures import ThreadPoolExecutor
import asyncio
from datetime import datetime
from pathlib import Path
import shutil
import tempfile
import unittest
import os
from unittest.mock import patch

from video_studio.operation_progress import reserve_export
from video_studio.render import run_encoding


class OperationProgressTests(unittest.TestCase):
    def test_editor_builds_persistent_status_panel(self):
        from nicegui import Client, ui
        from video_studio.ui import build_editor

        async def inspect_editor():
            with Client(ui.page("/progress-test")) as client:
                build_editor()
                labels = [element for element in client.elements.values()
                          if isinstance(element, ui.label) and element.text == "Sin operaciones pendientes"]
                bars = [element for element in client.elements.values()
                        if isinstance(element, ui.linear_progress) and "data-operation-progress" in element.props]
                self.assertEqual(len(labels), 1)
                self.assertTrue(labels[0].visible)
                self.assertEqual(len(bars), 1)
                self.assertFalse(bars[0].visible)

        with tempfile.TemporaryDirectory() as config, patch.dict(os.environ, {"VIDEO_STUDIO_CONFIG_DIR": config}):
            asyncio.run(inspect_editor())

    def test_export_name_and_collisions(self):
        with tempfile.TemporaryDirectory() as directory:
            now = datetime(2026, 12, 23, 14, 7)
            first = reserve_export(directory, "Mi vídeo / prueba", now)
            first.write_bytes(b"existing")
            second = reserve_export(directory, "Mi vídeo / prueba", now)
            self.assertEqual(first.name, "Mi vídeo _ prueba_23-12-2026_14-07.mp4")
            self.assertEqual(second.name, "Mi vídeo _ prueba_23-12-2026_14-07_2.mp4")
            self.assertEqual(first.read_bytes(), b"existing")

    def test_concurrent_reservations_are_unique(self):
        with tempfile.TemporaryDirectory() as directory:
            with ThreadPoolExecutor(max_workers=8) as pool:
                paths = list(pool.map(lambda _: reserve_export(directory, "Vídeo", datetime(2026, 1, 1)), range(20)))
            self.assertEqual(len(set(paths)), 20)
            self.assertTrue(all(path.exists() for path in paths))

    def test_empty_and_long_titles(self):
        with tempfile.TemporaryDirectory() as directory:
            self.assertTrue(reserve_export(directory, "../").name.startswith("_"))
            self.assertTrue(reserve_export(directory, "").name.startswith("Vídeo_"))
            path = reserve_export(directory, "á" * 300)
            self.assertLess(len(path.name.encode()), 256)

    @unittest.skipUnless(shutil.which("ffmpeg"), "FFmpeg no disponible")
    def test_encoding_reports_real_progress(self):
        with tempfile.TemporaryDirectory() as directory:
            values = []
            run_encoding(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
                          "color=black:s=64x64:r=10", "-t", "1", str(Path(directory) / "out.mp4")],
                         directory, 1, values.append)
            self.assertTrue(values)
            self.assertTrue(all(0 <= value <= 1 for value in values))

    @unittest.skipUnless(shutil.which("ffmpeg"), "FFmpeg no disponible")
    def test_encoding_failure_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(RuntimeError):
                run_encoding(["ffmpeg", "-v", "error", "-i", "missing-input"], directory, 1, lambda _: None)
