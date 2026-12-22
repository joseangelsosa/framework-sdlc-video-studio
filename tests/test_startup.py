"""NiceGUI puede reejecutar el punto de entrada como archivo."""
from pathlib import Path
import runpy
import sys
from types import ModuleType
import unittest
from unittest.mock import patch


class StartupTests(unittest.TestCase):
    def test_entrypoint_imports_without_package_context(self):
        nicegui = ModuleType("nicegui")
        nicegui.run = object()
        nicegui.ui = object()
        entrypoint = Path(__file__).resolve().parents[1] / "video_studio/ui.py"
        with patch.dict(sys.modules, {"nicegui": nicegui}):
            namespace = runpy.run_path(str(entrypoint))
        self.assertTrue(callable(namespace["main"]))
        self.assertEqual(namespace["__package__"], "")
