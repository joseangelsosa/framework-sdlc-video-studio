import ast
from pathlib import Path
import unittest

from video_studio.edit_history import EditHistory
from video_studio.operation_catalog import FILE_OPERATIONS, OPERATIONS, PANEL_OPERATIONS, RENDER_OPERATIONS, describe, markdown
from video_studio.project import Project
from video_studio.timeline import append_scene


ROOT = Path(__file__).resolve().parents[1]


class OperationCatalogTests(unittest.TestCase):
    def setUp(self):
        self.project = Project("Prueba", clips=[])
        for _ in range(2):
            append_scene(self.project, self.project.add_scene())

    def test_context_identifies_block_and_clip(self):
        p = self.project
        scene = p.scenes[1]
        clip = next(c for c in p.clips if c.scene_id == scene.id and c.kind == "audio")
        self.assertEqual(describe("script", p, scene_ids=[scene.id]).text, "Guion · Bloque 2")
        entry = describe("trim", p, clip_ids=[clip.id])
        self.assertEqual((entry.icon, entry.text), ("content_cut", "Recortar · Voz · Bloque 2"))
        multiple = describe("delete", p, clip_ids=[c.id for c in p.clips])
        self.assertEqual((multiple.icon, multiple.text), ("delete", "Eliminar · 4 clips"))

    def test_history_keeps_icon_and_description(self):
        p = self.project
        history = EditHistory()
        history.reset(p)
        p.scenes[0].script = "Nuevo"
        entry = describe("script", p, scene_ids=[p.scenes[0].id])
        history.record(p, entry.text, entry.icon)
        self.assertEqual((history.actions[0].icon, history.actions[0].label), ("edit", "Guion · Bloque 1"))

    def test_documentation_matches_catalog(self):
        self.assertEqual((ROOT / "docs/HISTORIAL-OPERACIONES.md").read_text(), markdown())

    def test_screen_capture_operations_are_registered(self):
        from video_studio.operation_catalog import APPLICATION_OPERATIONS
        self.assertEqual(APPLICATION_OPERATIONS["screen_capture"].template, "Capturar pantalla")
        for key in ("capture_image", "capture_video"):
            self.assertIn("Bloque 1", describe(key, self.project, scene_ids=[self.project.scenes[0].id]).text)

    def test_link_descriptions_identify_both_tracks(self):
        for operation in ("link_pair", "unlink_pair"):
            self.assertIn("visual y voz", OPERATIONS[operation].template)
        for operation in ("link_subtitle", "unlink_subtitle"):
            self.assertIn("voz y subtítulos", OPERATIONS[operation].template)

    def test_subtitle_split_and_join_are_documented(self):
        for key, word in (("subtitle_split", "Dividir"), ("subtitle_join", "Unir"), ("subtitle_move", "Desplazar")):
            self.assertIn(word, describe(key, self.project).text)

    def test_subtitle_timing_is_documented(self):
        self.assertEqual(OPERATIONS["subtitle_timing"].icon, "schedule")
        self.assertIn("Ajustar tiempo de subtítulo", describe("subtitle_timing", self.project).text)

    def test_file_operations_are_documented_and_wired(self):
        source = (ROOT / "video_studio/ui.py").read_text()
        self.assertEqual(FILE_OPERATIONS["open_project"].icon, "folder_open")
        self.assertEqual(FILE_OPERATIONS["save_project"].icon, "save")
        for key in FILE_OPERATIONS.keys() - {"open_project", "save_project", "create_guided_images"}:
            self.assertIn(f'FILE_OPERATIONS["{key}"].icon', source)
        self.assertEqual(PANEL_OPERATIONS["create_images"], FILE_OPERATIONS["create_guided_images"])
        self.assertEqual(PANEL_OPERATIONS["open"], FILE_OPERATIONS["open_project"])
        self.assertEqual(PANEL_OPERATIONS["save"], FILE_OPERATIONS["save_project"])
        for key in PANEL_OPERATIONS:
            self.assertIn(f'panel_button("{key}"', source)

    def test_render_cancel_is_documented_and_wired(self):
        source = (ROOT / "video_studio/ui.py").read_text()
        self.assertEqual(RENDER_OPERATIONS["cancel_render"].icon, "stop_circle")
        self.assertIn('RENDER_OPERATIONS["cancel_render"].icon', source)
        self.assertIn('spec = RENDER_OPERATIONS[operation]', source)
        for action, key in (("start", "preview_start"), ("play", "preview"), ("end", "preview_end")):
            self.assertIn(key, RENDER_OPERATIONS)
            self.assertIn(f'("{action}", "{key}")', source)
        self.assertEqual(RENDER_OPERATIONS["preview_stop"].icon, "stop")
        self.assertIn('RENDER_OPERATIONS["preview_stop"]', source)
        self.assertIn('RENDER_OPERATIONS["preview_volume"]', source)
        self.assertIn("regenerar narraciones", OPERATIONS["project_voice"].template)

    def test_editor_save_operations_are_registered(self):
        tree = ast.parse((ROOT / "video_studio/ui.py").read_text())
        used = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "save":
                self.assertTrue(node.args)
                arg = node.args[0]
                if isinstance(arg, ast.Constant):
                    used.add(arg.value)
                elif isinstance(arg, ast.IfExp):
                    used.update(x.value for x in (arg.body, arg.orelse) if isinstance(x, ast.Constant))
        self.assertLessEqual(used, set(OPERATIONS))
        for key in ("image", "audio", "video_start", "video_end"):
            self.assertIn(key, OPERATIONS)
