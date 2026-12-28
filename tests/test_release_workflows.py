"""Contratos de los flujos de preparación y vista previa de la candidata."""
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from video_studio import ai_package, prompt_profiles, transcriptions
from video_studio.live_preview import image_preview_path, prepare_image_preview, playback_plan
from video_studio.project import Project
from video_studio.timeline import Clip
from video_studio.video_preparation import proxy_filename

UI = (Path(__file__).resolve().parents[1] / "video_studio/ui.py").read_text()


class ReleaseWorkflowTests(unittest.TestCase):
    def test_compression_progress(self):
        self.assertIn('ui.dialog().props("persistent") as compression_dialog', UI)
        self.assertIn('compression_bar.value =', UI)
        self.assertIn('progress=updates.put', UI)

    def test_compression_success(self):
        self.assertIn('await worker\n        compression_status("Comprobando', UI)
        self.assertIn('await compress_with_progress(source, output)', UI)
        self.assertIn('compression_dialog.close()', UI)

    def test_compression_error(self):
        from video_studio.video_preparation import prepare_proxy
        with tempfile.TemporaryDirectory() as d:
            src, dst = Path(d) / "in.mp4", Path(d) / "out.mp4"
            dst.write_bytes(b"partial")
            with patch("video_studio.video_preparation.inspect_video", return_value=(30, True)), \
                 patch("video_studio.video_preparation.run_encoding", side_effect=RuntimeError("fallo")):
                with self.assertRaises(RuntimeError):
                    prepare_proxy(src, dst)
            self.assertFalse(dst.exists())

    def test_separate_entries(self):
        self.assertIn('ui.button("Editar vídeo con prompt de IA"', UI)
        self.assertIn('FILE_OPERATIONS["create_guided_images"]', UI)
        self.assertIn('on_click=lambda: choose_project(open_default_guided)', UI)

    def test_visual_policies(self):
        profiles = prompt_profiles.defaults()
        original = prompt_profiles.with_instructions(profiles["demo-corta"], "CONTRATO", "original")
        generated = prompt_profiles.with_instructions(profiles["demo-corta"], "CONTRATO", "generated")
        self.assertIn("Usa capture", original)
        self.assertIn("pregúntame si autorizo", original)
        self.assertIn("No inventes pantallas", generated)
        self.assertIn("CONTRATO", generated)

    def test_session_import_outcomes(self):
        body = UI.split("async def import_session():", 1)[1].split("profiles = prompt_profiles", 1)[0]
        self.assertIn("await activate(project, root", body)
        self.assertIn("focus_montage()", body)
        self.assertIn("clear_session_response()", body)
        self.assertIn("Corrígelo y vuelve a subirlo", body)

    def test_input_package(self):
        with tempfile.TemporaryDirectory() as d:
            proxy = Path(d) / "VideoStudio-Light-demo.mp4"
            proxy.write_bytes(b"light")
            dest = Path(d) / "input.zip"
            ai_package.write_ai_package(dest, proxy, "prompt", b"WEBVTT", "voz.vtt",
                                        b"logo", "logo.png", {"ref.png": b"ref"})
            with ZipFile(dest) as z:
                self.assertEqual(z.read(proxy.name), b"light")
                self.assertEqual(z.read("PROMPT.txt"), b"prompt")
                self.assertEqual(set(z.namelist()), {proxy.name, "PROMPT.txt", "LEEME.txt",
                                 "transcripcion/voz.vtt", "logo/logo.png", "referencias/ref.png"})

    def test_brand_and_visual_instructions(self):
        self.assertIn("espera mi validación", prompt_profiles.GENERAL_INSTRUCTIONS)
        self.assertIn("Revisa toda la grabación", prompt_profiles.VISUAL_POLICIES["original"]["instructions"])

    def test_progressive_steps(self):
        self.assertIn('show_session_step(3)', UI)
        self.assertIn('show_session_step(4)', UI)
        self.assertIn('if kind == "package" and preparation["step"] < 4:', UI)

    def test_proxy_name(self):
        self.assertEqual(proxy_filename("carpeta/Una sesión.mov"), "VideoStudio-Light-Una sesión.mp4")

    def test_transcript_valid(self):
        vtt = b"WEBVTT\n\n00:00:01.000 --> 00:00:02.000\nHola\n"
        text = transcriptions.read_transcript("voz.vtt", vtt)
        self.assertIn("00:00:01.000", text)
        self.assertIn(text, transcriptions.with_transcript("prompt", text))
        buf = io.BytesIO()
        with ZipFile(buf, "w") as z:
            z.writestr("word/document.xml", '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:p><w:r><w:t>Hola</w:t></w:r></w:p></w:document>')
        self.assertEqual(transcriptions.read_transcript("voz.docx", buf.getvalue()), "Hola")

    def test_transcript_invalid_and_reset(self):
        with self.assertRaises(ValueError):
            transcriptions.read_transcript("voz.vtt", b"invalid")
        with self.assertRaises(ValueError):
            transcriptions.read_transcript("voz.docx", b"invalid")
        self.assertIn('clear_session_transcript()', UI)
        self.assertIn('if preparation["step"] >= 3:', UI)

    def test_responsive_and_transport(self):
        from video_studio.timeline_view import STYLE_AND_SCRIPT
        self.assertIn("overflow:auto", STYLE_AND_SCRIPT)
        self.assertIn("@media (max-width:600px)", STYLE_AND_SCRIPT)
        for action in ("start", "play", "pause", "end"):
            self.assertIn(f'("{action}",', UI)

    def test_image_cache_and_fallback(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "image.png").write_bytes(b"original")
            project = Project("Prueba", clips=[])
            scene = project.add_scene()
            scene.image = "image.png"
            project.clips = [Clip("image", scene.id, "image", 0, 60)]
            def plan():
                return playback_plan(project, root, lambda p: Path(p).name, "t", "r")["visual"][0]
            target = image_preview_path(root, scene.image)
            self.assertIsNone(plan()["preview_url"])
            def encode(args):
                Path(args[-1]).write_bytes(b"cache")
            with patch("video_studio.render.run", side_effect=encode) as run:
                self.assertEqual(prepare_image_preview(root, scene.image, "ffmpeg"), target)
                self.assertEqual(prepare_image_preview(root, scene.image, "ffmpeg"), target)
                self.assertEqual(run.call_count, 1)
            self.assertEqual(plan()["preview_url"], target.name)
            self.assertEqual((root / "image.png").read_bytes(), b"original")
