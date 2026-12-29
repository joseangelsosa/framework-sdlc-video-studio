import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from tools import install
from video_studio import voice_environment, voice_setup
from video_studio.narration import VOICES
from video_studio.subtitle_image import render_subtitle


class PortableInstallationTests(unittest.TestCase):
    def test_auto_and_custom_runtime_use_distinct_caches(self):
        with patch.object(voice_environment.sys, "platform", "win32"), \
                patch.dict(os.environ, {"LOCALAPPDATA": "/local"}):
            python, env = voice_environment.voice_runtime("auto")
            self.assertEqual(python, Path(sys.executable).absolute())
            self.assertEqual(env["HF_HOME"], str(Path("/local/Video Studio/huggingface")))
            self.assertEqual(env["HF_HUB_OFFLINE"], "1")
            self.assertEqual(env["HF_HUB_CACHE"], str(Path("/local/Video Studio/huggingface/hub")))
            custom = Path("/old/.venv/Scripts/python.exe")
            _, env = voice_environment.voice_runtime(str(custom))
            self.assertEqual(env["HF_HOME"], str(Path("/old/cache/huggingface")))

    def test_macos_cache(self):
        with patch.object(voice_environment.sys, "platform", "darwin"):
            self.assertEqual(voice_environment.cache_home(), Path.home() / "Library/Caches/Video Studio")

    def test_offline_verification_uses_all_published_voices(self):
        requests = []

        def worker(args, **kwargs):
            request = json.loads(kwargs["input"])
            requests.append((request["language"], request["voice"]))
            self.assertEqual(kwargs["env"]["HF_HUB_OFFLINE"], "1")
            Path(request["output"]).write_bytes(b"wav")
            return subprocess.CompletedProcess(args, 0, "{}", "")

        with patch.object(voice_setup.subprocess, "run", side_effect=worker):
            voice_setup.prepare(download=False)
        self.assertEqual(requests, [(lang, voice) for lang, voices in VOICES.items() for voice in voices])

    def test_offline_verification_reports_failure(self):
        result = subprocess.CompletedProcess([], 1, "", "modelo ausente")
        with patch.object(voice_setup.subprocess, "run", return_value=result):
            with self.assertRaisesRegex(RuntimeError, "modelo ausente"):
                voice_setup.prepare(download=False)

    def test_download_uses_the_same_cache_as_the_offline_worker(self):
        download = Mock()

        def worker(args, **kwargs):
            request = json.loads(kwargs["input"])
            Path(request["output"]).write_bytes(b"wav")
            return subprocess.CompletedProcess(args, 0, "{}", "")

        with patch.dict(sys.modules, {"huggingface_hub": SimpleNamespace(snapshot_download=download)}), \
                patch.dict(os.environ), patch.object(voice_setup.subprocess, "run", side_effect=worker):
            voice_setup.prepare(download=True)
            cache = voice_environment.voice_runtime("auto")[1]["HF_HUB_CACHE"]
            self.assertEqual(download.call_args.kwargs["cache_dir"], cache)
            self.assertEqual(os.environ["HF_HOME"], str(Path(cache).parent))

    def test_video_tools_require_encoders(self):
        results = [subprocess.CompletedProcess([], 0, "", ""),
                   subprocess.CompletedProcess([], 0, "", ""),
                   subprocess.CompletedProcess([], 0, " V..... libx264 H.264\n", "")]
        with patch.object(voice_setup.shutil, "which", return_value="tool"), \
                patch.object(voice_setup.subprocess, "run", side_effect=results):
            with self.assertRaisesRegex(RuntimeError, "aac"):
                voice_setup.check_video_tools()

    def test_installer_reuses_environment_and_prepares_voice(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            python = root / ".venv/bin/python"
            python.parent.mkdir(parents=True)
            python.touch()
            with patch.object(install, "ROOT", root), patch.object(install.sys, "platform", "darwin"), \
                    patch.object(install.platform, "machine", return_value="arm64"), \
                    patch.object(install, "refresh_tool_path"), \
                    patch.object(install.shutil, "which", return_value="tool"), \
                    patch.object(install.sys, "argv", ["install.py", "--system"]), \
                    patch.object(install, "system_tools") as system, patch.object(install, "run") as run:
                install.main()
            system.assert_called_once()
            commands = [call.args for call in run.call_args_list]
            self.assertIn((".[voice]"), commands[1])
            self.assertEqual(commands[-1], (str(python), "-m", "video_studio.voice_setup"))
            self.assertEqual(commands[-2][1:], ("-m", "spacy", "download", "en_core_web_sm"))

    def test_installer_without_voice_on_unsupported_architecture(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            python = root / ".venv/bin/python"
            python.parent.mkdir(parents=True)
            python.touch()
            with patch.object(install, "ROOT", root), patch.object(install.sys, "platform", "darwin"), \
                    patch.object(install.platform, "machine", return_value="x86_64"), \
                    patch.object(install, "refresh_tool_path"), \
                    patch.object(install.shutil, "which", return_value="tool"), \
                    patch.object(install.sys, "argv", ["install.py", "--without-voice"]), \
                    patch.object(install, "run") as run:
                install.main()
            commands = [call.args for call in run.call_args_list]
            self.assertIn(".", commands[1])
            self.assertEqual(commands[-1][-1], "--tools-only")

    def test_video_tools_accept_required_encoders(self):
        results = [subprocess.CompletedProcess([], 0, "", ""),
                   subprocess.CompletedProcess([], 0, "", ""),
                   subprocess.CompletedProcess([], 0, " V..... libx264 H.264\n A..... aac AAC\n", "")]
        with patch.object(voice_setup.shutil, "which", return_value="tool"), \
                patch.object(voice_setup.subprocess, "run", side_effect=results) as run:
            voice_setup.check_video_tools()
        self.assertEqual([call.args[0][0] for call in run.call_args_list], ["ffmpeg", "ffprobe", "ffmpeg"])

    def test_windows_uses_portable_subtitle_adapter(self):
        with patch("video_studio.subtitle_image.sys.platform", "win32"), \
                patch("video_studio.subtitle_image._portable_subtitle") as adapter:
            render_subtitle("Texto", 640, 360, 4, "out.png", "white", .25)
        adapter.assert_called_once_with("Texto", 640, 360, 4, "out.png", "white", .25)

    @unittest.skipUnless(importlib.util.find_spec("PIL"), "Pillow necesario")
    def test_portable_subtitles_are_transparent_png(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "subtitle.png"
            with patch("video_studio.subtitle_image.sys.platform", "win32"):
                render_subtitle("Texto de prueba", 640, 360, 4, path, "white", .25)
            with Image.open(path) as image:
                self.assertEqual(image.size, (640, 360))
                self.assertEqual(image.getpixel((10, 10))[3], 0)
                self.assertAlmostEqual(image.getpixel((40, 325))[3], 64, delta=2)
