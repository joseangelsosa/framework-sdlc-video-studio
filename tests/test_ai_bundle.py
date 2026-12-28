from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import AsyncMock
from zipfile import ZIP_STORED, ZipFile

from video_studio.ai_package import FULL_PACKAGE, TEXT_PACKAGE, write_ai_bundle, write_ai_package
from video_studio import prompt_profiles, session_video
from video_studio.video_preparation import prepare_analysis_copy


class AiBundleTests(unittest.TestCase):
    def test_bundle_contains_independent_packages_with_shared_instructions(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            video = root / "input.mov"
            video.write_bytes(b"video")
            bundle = write_ai_bundle(root / "bundle.zip", video, "source_id: abc",
                b"WEBVTT", "voz.vtt", b"logo", "logo.png", {"ref.png": b"ref"},
                video_name="grabacion.mov")
            with ZipFile(bundle) as outer:
                self.assertEqual(set(outer.namelist()), {FULL_PACKAGE, TEXT_PACKAGE})
                self.assertEqual(outer.getinfo(FULL_PACKAGE).compress_type, ZIP_STORED)
                with ZipFile(BytesIO(outer.read(FULL_PACKAGE))) as full, \
                        ZipFile(BytesIO(outer.read(TEXT_PACKAGE))) as text:
                    self.assertEqual(full.read("grabacion.mov"), b"video")
                    self.assertEqual(full.read("PROMPT.txt"), b"source_id: abc")
                    self.assertNotIn("grabacion.mov", text.namelist())
                    self.assertIn(b"source_id: abc", text.read("PROMPT.txt"))
                    self.assertIn(b"misma conversaci", text.read("LEEME.txt"))
                    for name in ("transcripcion/voz.vtt", "logo/logo.png", "referencias/ref.png"):
                        self.assertEqual(full.read(name), text.read(name))

    def test_text_package_needs_no_video_and_bundle_requires_one(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            package = write_ai_package(root / "text.zip", None, "Nuevo perfil")
            with ZipFile(package) as archive:
                self.assertEqual(set(archive.namelist()), {"PROMPT.txt", "LEEME.txt"})
                self.assertIn("Nuevo perfil", archive.read("PROMPT.txt").decode())
            with self.assertRaises(ValueError):
                write_ai_bundle(root / "bundle.zip", None, "prompt")
            self.assertFalse((root / "bundle.zip").exists())

    def test_profile_changes_keep_the_same_source_identity(self):
        source_id = "a" * 32
        prompts = [prompt_profiles.with_instructions(prompt_profiles.defaults()[key],
            session_video.mixed_prompt(source_id, 300)) for key in ("demo-corta", "reunion")]
        self.assertNotEqual(prompts[0], prompts[1])
        for prompt in prompts:
            self.assertIn(source_id, prompt)
            self.assertIn('"source_frames": 300', prompt)


class AnalysisCopyTests(unittest.IsolatedAsyncioTestCase):
    async def test_skip_and_default_compression(self):
        source, target = Path("original.mov"), Path("light.mp4")
        compress = AsyncMock()
        self.assertEqual(await prepare_analysis_copy(source, target, True, compress), source)
        compress.assert_not_awaited()
        self.assertEqual(await prepare_analysis_copy(source, target, False, compress), target)
        compress.assert_awaited_once_with(source, target)
