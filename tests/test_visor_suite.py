"""Contrato del registro de pruebas del visor."""
import json
from pathlib import Path
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ViewerSuiteTests(unittest.TestCase):
    def test_mobile_suite_is_registered_with_local_adapter(self):
        registry = json.loads((ROOT / "visor.scenarios.json").read_text())
        self.assertEqual(registry["version"], 1)
        scenario = next(s for s in registry["scenarios"] if s["id"] == "editor-movil")
        adapter = (ROOT / scenario["adapter"]).resolve()
        self.assertTrue(adapter.is_relative_to(ROOT))
        self.assertTrue(adapter.is_file())
        self.assertTrue((adapter.parent / "serve_editor.py").is_file())
        source = adapter.read_text()
        self.assertIn("export async function prepare", source)
        self.assertIn("export async function run", source)

    @unittest.skipUnless(shutil.which("node"), "Node.js no disponible")
    def test_adapter_has_valid_javascript(self):
        subprocess.run(["node", "--check", str(ROOT / "tests/visor/editor-movil.mjs")],
                       check=True, capture_output=True)
