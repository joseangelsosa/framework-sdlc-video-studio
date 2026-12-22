import ast
from pathlib import Path
import unittest


class SourceTests(unittest.TestCase):
    def test_python_sources_parse(self):
        for path in (Path(__file__).resolve().parents[1] / "video_studio").glob("*.py"):
            with self.subTest(path=path.name):
                ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
