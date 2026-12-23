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
        for label in ("Marcar inicio en el cursor", "Marcar fin en el cursor", "Ajustar inicio y fin automáticamente"):
            self.assertIn(label, toolbar)
        self.assertIn('data-tip=', source)
        self.assertIn("aria-label=", source)
        self.assertIn("},250)", STYLE_AND_SCRIPT)
        self.assertIn(".vs-range-tools", STYLE_AND_SCRIPT)
        self.assertNotIn('classes("vs-output-panel")', source)
