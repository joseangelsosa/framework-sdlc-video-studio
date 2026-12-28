import json
from pathlib import Path
import unittest

from video_studio.content import example, example_json, import_content, prompt
from video_studio.timeline_view import STYLE_AND_SCRIPT


class GuidedCreationTests(unittest.TestCase):
    def test_prompt_guides_questions_and_uses_copyable_contract(self):
        text = prompt()
        for term in ("preguntas funcionales", "objetivo", "público", "duración", "imágenes",
                     "guion", "ZIP", "AIDT_Video.json", "image_prompt"):
            self.assertIn(term, text)
        self.assertIn(example_json(), text)
        self.assertEqual(json.loads(example_json()), example())
        project = import_content(json.loads(example_json()), None, None)
        self.assertEqual([scene.role for scene in project.scenes], ["opening", "content", "content", "closing"])
        self.assertIn("dos segundos", text)
        self.assertIn("image_prompt", text)

    def test_dialog_offers_copy_and_upload_without_json_view(self):
        source = (Path(__file__).resolve().parents[1] / "video_studio/ui.py").read_text()
        dialog = source.split('with ui.dialog() as zip_dialog', 1)[1].split('preparation =', 1)[0]
        self.assertIn('ui.button("Copiar prompt"', dialog)
        self.assertIn('prompt_profiles.with_instructions', dialog)
        self.assertIn('ui.clipboard.write(content.example_json())', dialog)
        self.assertIn('on_upload=upload_package', dialog)
        self.assertLess(dialog.index('Copiar JSON'), dialog.index('Seleccionar paquete ZIP'))
        self.assertIn('ui.textarea("Prompt completo").props("readonly', dialog)
        self.assertIn('image_prompt_preview.value = image_prompt()', source)
        self.assertIn('object-position:left center', STYLE_AND_SCRIPT)
