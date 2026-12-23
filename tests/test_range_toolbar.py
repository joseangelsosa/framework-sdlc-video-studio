from pathlib import Path
import unittest

from video_studio.timeline_view import STYLE_AND_SCRIPT


class RangeToolbarTests(unittest.TestCase):
    def test_icon_actions_and_descriptions(self):
        source = (Path(__file__).resolve().parents[1] / "video_studio" / "ui.py").read_text()
        toolbar = source.split('classes("vs-range-tools")', 1)[1].split('classes("vs-timeline")', 1)[0]
        self.assertIn('mark_boundary("start")', toolbar)
        self.assertIn('mark_boundary("end")', toolbar)
        self.assertIn('on_click=restore_automatic', toolbar)
        for label in ("Marcar inicio", "Marcar fin", "Ajustar automáticamente"):
            self.assertIn(f'aria-label="{label}"', toolbar)
        self.assertEqual(toolbar.count('title="'), 3)
        self.assertIn(".vs-range-tools", STYLE_AND_SCRIPT)
        self.assertNotIn('classes("vs-output-panel")', source)
