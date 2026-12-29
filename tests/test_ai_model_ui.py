"""Recorridos del configurador y el chat con el cliente simulado."""
import asyncio
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


async def model_flow():
    import httpx
    from nicegui import core, ui
    from nicegui.testing.general import prepare_simulation
    from nicegui.testing.user import User
    from nicegui.testing.user_interaction import UserInteraction
    from video_studio import app_settings, prompt_profiles, settings_ui
    from video_studio.text_chat_ui import open_text_chat
    from video_studio.openai_creation import OpenAICreation

    app_settings.initialize()
    legacy_mode = "--legacy" in sys.argv
    if legacy_mode:
        legacy = app_settings.ai_connection()
        legacy.update(base_url="https://gateway.example/v1", key="test-key", model="luna")
        legacy.pop("models")
        app_settings.write("ai-connection.json", legacy)
    preferences = app_settings.settings()
    requests = []

    def request(client, path, payload=None, binary=False):
        requests.append(payload)
        return {"output": [{"type": "message", "content": [
            {"type": "output_text", "text": "Respuesta de prueba"}]}]}

    @ui.page("/")
    def page():
        def persist(updated):
            saved = app_settings.save_settings(updated, previous=preferences)
            preferences.clear()
            preferences.update(saved)
            return True

        settings = settings_ui.create_settings_dialog(
            preferences, persist, prompt_profiles.defaults(), lambda: None,
            lambda _: None, lambda *a, **k: None)
        ui.button("Ajustes de prueba", on_click=settings)
        ui.button("Chat de prueba", on_click=lambda: open_text_chat(lambda: "Contexto", lambda _: None))

    prepare_simulation()
    os.environ["NICEGUI_USER_SIMULATION"] = "true"
    with patch.object(OpenAICreation, "request", request):
        async with core.app.router.lifespan_context(core.app), httpx.AsyncClient(
            transport=httpx.ASGITransport(core.app), base_url="http://test"
        ) as client:
            user = User(client)
            await user.open("/")

            def element(kind, prop, value):
                return next(e for e in user.client.elements.values()
                            if isinstance(e, kind) and e.props.get(prop) == value)

            def click(label):
                UserInteraction(user, {element(ui.button, "label", label)}, None).click()

            def field(kind, label):
                return element(kind, "aria-label", label)

            async def wait_for_count(count):
                for _ in range(100):
                    if len(requests) >= count:
                        await asyncio.sleep(0.05)
                        return
                    await asyncio.sleep(0.02)
                raise AssertionError("No se recibió la petición esperada")

            if legacy_mode:
                click("Chat de prueba")
                model = element(ui.select, "label", "Modelo")
                assert model.value == "luna"
                entry = element(ui.textarea, "label", "Escribe tu mensaje")
                entry.value = "Hola anterior"
                click("Enviar")
                await wait_for_count(1)
                assert requests[0]["model"] == "luna"
                user.client.delete()
                return

            click("Ajustes de prueba")
            click("Conexión de IA")
            field(ui.input, "URL base del middleware").value = "https://gateway.example/v1"
            field(ui.input, "Clave del middleware").value = "test-key"
            field(ui.textarea, "Modelos de IA · uno por línea").value = "luna\n\nterra\nsol\nluna\n "
            click("Guardar configuración")
            assert app_settings.ai_connection()["models"] == ["luna", "terra", "sol"]
            click("Ajustes de prueba")
            click("Conexión de IA")
            assert field(ui.textarea, "Modelos de IA · uno por línea").value == "luna\nterra\nsol"
            click("Cancelar")
            click("Chat de prueba")
            model = element(ui.select, "label", "Modelo")
            assert model.value == "luna"
            model.value = "terra"
            entry = element(ui.textarea, "label", "Escribe tu mensaje")
            entry.value = "Hola"
            click("Enviar")
            await wait_for_count(1)
            assert requests[0]["model"] == "terra"
            model.value = "sol"
            entry.value = "Continúa"
            click("Enviar")
            await wait_for_count(2)
            assert requests[1]["model"] == "sol"
            assert [m["role"] for m in requests[1]["input"]] == ["user", "assistant", "user"]
            assert [m["content"] for m in requests[1]["input"]] == ["Hola", "Respuesta de prueba", "Continúa"]
            user.client.delete()


class AIModelUITests(unittest.TestCase):
    def test_configure_reopen_and_select_models(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as config:
            result = subprocess.run([sys.executable, "-B", str(Path(__file__).resolve())],
                                    cwd=root, env=dict(os.environ, PYTHONPATH=str(root), VIDEO_STUDIO_CONFIG_DIR=config),
                                    capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_legacy_model_available_in_chat(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as config:
            result = subprocess.run([sys.executable, "-B", str(Path(__file__).resolve()), "--legacy"],
                                    cwd=root, env=dict(os.environ, PYTHONPATH=str(root), VIDEO_STUDIO_CONFIG_DIR=config),
                                    capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_save_failure_does_not_leave_partial_preferences(self):
        from video_studio import app_settings
        with tempfile.TemporaryDirectory() as config:
            app_settings.initialize(config)
            original = app_settings.ai_connection(config)
            changed = {**original, "mode": "direct", "models": ["test"], "model": "test"}
            with patch.object(app_settings, "save_ai_connection", side_effect=OSError("disk")):
                called = []
                with self.assertRaises(OSError):
                    app_settings.save_preferences_with_ai({}, changed, lambda x: called.append(x), config)
                self.assertEqual(called, [])
            self.assertEqual(app_settings.ai_connection(config), original)
            self.assertFalse(app_settings.save_preferences_with_ai({}, changed, lambda _: False, config))
            self.assertEqual(app_settings.ai_connection(config), original)
            with self.assertRaisesRegex(ValueError, "fallo"):
                app_settings.save_preferences_with_ai({}, changed,
                    lambda _: (_ for _ in ()).throw(ValueError("fallo")), config)
            self.assertEqual(app_settings.ai_connection(config), original)

    def test_stale_settings_do_not_overwrite_new_models(self):
        from video_studio import app_settings
        with tempfile.TemporaryDirectory() as config:
            app_settings.initialize(config)
            original = app_settings.ai_connection(config)
            snapshot = app_settings.ai_connection_snapshot(config)
            newer = {**original, "mode": "direct", "model": "terra", "models": ["terra"]}
            app_settings.save_ai_connection(newer, config)
            self.assertTrue(app_settings.save_preferences_with_ai(
                {}, original, lambda _: True, config, original, snapshot))
            self.assertEqual(app_settings.ai_connection(config), newer)
            stale_edit = {**original, "mode": "direct", "model": "sol", "models": ["sol"]}
            with self.assertRaisesRegex(ValueError, "otra pestaña"):
                app_settings.save_preferences_with_ai(
                    {}, stale_edit, lambda _: True, config, original, snapshot)
            self.assertEqual(app_settings.ai_connection(config), newer)

    def test_invalid_connection_can_be_repaired_and_rolled_back(self):
        from video_studio import app_settings
        with tempfile.TemporaryDirectory() as config:
            app_settings.initialize(config)
            path = Path(config) / "ai-connection.json"
            path.write_bytes(b"{invalid")
            snapshot = app_settings.ai_connection_snapshot(config)
            fallback = app_settings.read_default("ai-connection.json")
            self.assertTrue(app_settings.save_preferences_with_ai(
                {}, fallback, lambda _: True, config, fallback, snapshot))
            self.assertEqual(path.read_bytes(), b"{invalid")
            repaired = {**fallback, "mode": "direct", "model": "luna", "models": ["luna"]}
            self.assertFalse(app_settings.save_preferences_with_ai(
                {}, repaired, lambda _: False, config, fallback, snapshot))
            self.assertEqual(path.read_bytes(), b"{invalid")
            self.assertTrue(app_settings.save_preferences_with_ai(
                {}, repaired, lambda _: True, config, fallback, snapshot))
            self.assertEqual(app_settings.ai_connection(config)["models"], ["luna"])

    def test_invalid_connection_field_types_use_recovery_path(self):
        from video_studio import app_settings
        with tempfile.TemporaryDirectory() as config:
            app_settings.initialize(config)
            for invalid in ({"models": [7]}, {"models": None}, {"key": 12}, {"bearer": "true"}):
                with self.subTest(invalid=invalid):
                    app_settings.write("ai-connection.json", invalid, config)
                    with self.assertRaisesRegex(ValueError, "Configuración de IA inválida"):
                        app_settings.ai_connection(config)
                    snapshot = app_settings.ai_connection_snapshot(config)
                    fallback = app_settings.read_default("ai-connection.json")
                    repaired = {**fallback, "mode": "direct", "model": "luna", "models": ["luna"]}
                    self.assertTrue(app_settings.save_preferences_with_ai(
                        {}, repaired, lambda _: True, config, fallback, snapshot))
                    self.assertEqual(app_settings.ai_connection(config)["models"], ["luna"])

    def test_failed_save_preserves_newer_connection(self):
        from video_studio import app_settings
        with tempfile.TemporaryDirectory() as config:
            app_settings.initialize(config)
            original = app_settings.ai_connection(config)
            first = {**original, "mode": "direct", "model": "luna", "models": ["luna"]}
            newer = {**first, "model": "sol", "models": ["sol"]}

            def other_save_then_fail(_):
                app_settings.save_ai_connection(newer, config)
                return False

            with self.assertRaisesRegex(OSError, "cambió durante el guardado"):
                app_settings.save_preferences_with_ai({}, first, other_save_then_fail, config)
            self.assertEqual(app_settings.ai_connection(config), newer)


if __name__ == "__main__":
    asyncio.run(model_flow())
