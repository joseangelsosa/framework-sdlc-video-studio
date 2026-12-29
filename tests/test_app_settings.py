"""Conservación y aplicación de preferencias personales."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from video_studio import app_settings, content, prompt_profiles, session_video
from video_studio.project import Project


class AppSettingsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.env = patch.dict(os.environ, {"VIDEO_STUDIO_CONFIG_DIR": self.temp.name})
        self.env.start()
        self.addCleanup(self.env.stop)

    def test_initialization_and_update_preserve_each_existing_file(self):
        app_settings.initialize()
        settings = app_settings.settings()
        self.assertEqual((settings["theme"], settings["language"]), ("dark", "es"))
        personal = self.directory / "prompts.json"
        personal.write_text('{"general": "Personal"}', encoding="utf-8")
        (self.directory / "languages/en.json").unlink()
        app_settings.initialize()
        self.assertEqual(personal.read_text(encoding="utf-8"), '{"general": "Personal"}')
        self.assertTrue((self.directory / "languages/en.json").exists())
        self.assertEqual(app_settings.prompt_settings()["general"], "Personal")
        self.assertIn("session_mixed", app_settings.prompt_settings())

    def test_saved_preferences_apply_only_to_new_projects(self):
        app_settings.initialize()
        prefs = app_settings.settings()
        prefs["theme"] = "light"
        prefs["language"] = "en"
        prefs["new_project"]["music_volume"] = 0.7
        prefs["new_project"]["subtitles_enabled"] = False
        app_settings.save_settings(prefs)
        reloaded = app_settings.settings()
        self.assertEqual((reloaded["theme"], reloaded["language"]), ("light", "en"))
        project = Project("Nuevo")
        app_settings.new_project(project, reloaded)
        self.assertEqual(project.music_volume, 0.7)
        self.assertFalse(project.subtitles_enabled)
        imported = Project("Sesión", narration_defaults={"language": "en-US", "voice": "af_heart", "speed": 1})
        app_settings.new_project(imported, reloaded)
        self.assertEqual(imported.narration_defaults["language"], "en-US")
        existing = Project.from_data(json.loads(json.dumps(__import__("dataclasses").asdict(project))))
        self.assertEqual(existing.music_volume, 0.7)

    def test_prompt_edits_reach_both_workflows_and_keep_contract(self):
        app_settings.initialize()
        texts = app_settings.prompt_settings()
        texts["general"] = "Instrucción personal"
        texts["images"] = "Crea imágenes personales"
        texts["session_mixed"] = "Edita mi sesión"
        app_settings.write("prompts.json", texts)
        profile = prompt_profiles.defaults()["demo-corta"]
        image = prompt_profiles.with_instructions(profile, content.prompt())
        session = prompt_profiles.with_instructions(profile, session_video.mixed_prompt("abc", 90), "original")
        self.assertIn("Instrucción personal", image)
        self.assertIn("Crea imágenes personales", image)
        self.assertIn('"blocks"', image)
        self.assertIn("AIDT_Video.json", image)
        self.assertIn("session.json", session)
        self.assertIn("Edita mi sesión", session)
        self.assertIn('"source_id": "abc"', session)
        self.assertIn('"source_frames": 90', session)

    def test_invalid_files_are_preserved_and_settings_rejected(self):
        app_settings.initialize()
        file = self.directory / "prompts.json"
        file.write_text("invalid", encoding="utf-8")
        with self.assertRaises(ValueError):
            app_settings.prompt_settings()
        app_settings.initialize()
        self.assertEqual(file.read_text(encoding="utf-8"), "invalid")
        prefs = app_settings.settings()
        prefs["new_project"]["music_volume"] = 3
        with self.assertRaises(ValueError):
            app_settings.save_settings(prefs)
        self.assertEqual(app_settings.settings()["new_project"]["music_volume"], 0.2)

    def test_languages_and_help_have_matching_ids(self):
        app_settings.initialize()
        es, en = (app_settings.language_catalog(lang) for lang in ("es", "en"))
        self.assertEqual(set(es["labels"]), set(en["labels"]))
        self.assertEqual(set(es["help"]), set(en["help"]))
        self.assertEqual(en["labels"]["Guardar"], "Save")
        self.assertEqual(en["help"]["app-settings"]["title"], "Application settings")
        file = self.directory / "languages/en.json"
        file.write_text('{"labels":{"Guardar":"My save"}}', encoding="utf-8")
        self.assertEqual(app_settings.language_catalog("en")["labels"]["Guardar"], "My save")
        self.assertIn("app-settings", app_settings.language_catalog("en")["help"])
        self.assertEqual(file.read_text(encoding="utf-8"), '{"labels":{"Guardar":"My save"}}')

    def test_legacy_profiles_are_adopted_only_when_destination_is_missing(self):
        legacy = self.directory / "legacy.json"
        profile = prompt_profiles.new_profile("Personal", "images", "Texto propio")
        legacy.write_text(json.dumps([profile]), encoding="utf-8")
        target = self.directory / "personal"
        app_settings.initialize(target, legacy_profiles=legacy)
        destination = target / "prompt-profiles.json"
        self.assertEqual(json.loads(destination.read_text()), [profile])
        destination.write_text("[]", encoding="utf-8")
        app_settings.initialize(target, legacy_profiles=legacy)
        self.assertEqual(destination.read_text(), "[]")

    def test_two_tabs_merge_independent_changes_and_reject_conflicts(self):
        app_settings.initialize()
        original = app_settings.settings()
        from copy import deepcopy
        first, second = deepcopy(original), deepcopy(original)
        first["new_project"]["resolution"] = "360p"
        app_settings.save_settings(first, previous=original)
        second["language"] = "en"
        saved = app_settings.save_settings(second, previous=original)
        self.assertEqual(saved["new_project"]["resolution"], "360p")
        self.assertEqual(saved["language"], "en")
        second["new_project"]["resolution"] = "480p"
        with self.assertRaises(ValueError):
            app_settings.save_settings(second, previous=original)
        self.assertEqual(app_settings.settings()["new_project"]["resolution"], "360p")

    def test_viewer_labels_and_user_content_are_separated(self):
        root = Path(__file__).resolve().parents[1] / "video_studio"
        labels = app_settings.read_default("languages/en.json")["labels"]
        for label in ("Silenciar vista previa", "Restaurar sonido de vista previa",
                      "Medidor no disponible con la salida nativa de Safari",
                      "Cargando medios de la vista previa…"):
            self.assertIn(label, labels)
        self.assertIn("data-live-subtitle data-vs-user", (root / "ui.py").read_text())
        self.assertIn('class="vs-caption" data-vs-user', (root / "timeline_view.py").read_text())
