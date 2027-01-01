from pathlib import Path
import unittest


class InstallationGuideTests(unittest.TestCase):
    def test_clone_commands_use_project_installer(self):
        readme = (Path(__file__).resolve().parents[1] / "README.md").read_text()
        guide = readme.split("## Instalar desde GitHub", 1)[1].split("## Inicio", 1)[0]
        self.assertEqual(guide.count("git clone https://github.com/joseangelsosa/"
                                     "framework-sdlc-video-studio.git video-studio"), 2)
        self.assertIn("python3.11 tools/install.py --system", guide)
        self.assertIn("py -3.11 tools/install.py --system", guide)

    def test_updates_require_fast_forward(self):
        readme = (Path(__file__).resolve().parents[1] / "README.md").read_text()
        guide = readme.split("### Actualizar una instalación existente", 1)[1].split("### Qué instala", 1)[0]
        self.assertEqual(guide.count("git pull --ff-only"), 2)
        self.assertIn("tools/install.py --system", guide)
