"""Interacción del diálogo de preferencias con el cliente simulado."""
import asyncio
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


async def settings_flow():
    import httpx
    from nicegui import core, ui
    from nicegui.testing.general import prepare_simulation
    from nicegui.testing.user import User
    from nicegui.testing.user_interaction import UserInteraction
    from video_studio import app_settings, prompt_profiles, settings_ui

    app_settings.initialize()
    preferences = app_settings.settings()
    profiles = prompt_profiles.defaults()

    @ui.page("/")
    def page():
        def persist(updated):
            saved = app_settings.save_settings(updated, previous=preferences)
            preferences.clear()
            preferences.update(saved)
            return True

        with ui.dialog() as manager, ui.card():
            def choose_profile():
                updated = {**preferences, "preparation": {
                    **preferences["preparation"], "session_profile": "demo-larga"}, "language": "en"}
                persist(updated)
                manager.close()

            ui.button("Elegir perfil de prueba", on_click=choose_profile)

        open_settings = settings_ui.create_settings_dialog(
            preferences, persist, profiles, manager.open, lambda _: None, lambda *a, **k: None)
        ui.button("Abrir ajustes", on_click=open_settings)

    prepare_simulation()
    os.environ["NICEGUI_USER_SIMULATION"] = "true"
    async with core.app.router.lifespan_context(core.app), httpx.AsyncClient(
        transport=httpx.ASGITransport(core.app), base_url="http://test"
    ) as client:
        user = User(client)
        await user.open("/")

        def element(kind, prop, value):
            return next(e for e in user.client.elements.values()
                        if isinstance(e, kind) and e.props.get(prop) == value)

        def click(label):
            e = element(ui.button, "label", label)
            UserInteraction(user, {e}, None).click()

        def field(kind, label):
            return element(kind, "aria-label", label)

        def panel(key):
            button = element(ui.button, "label", key)
            panels = sorted((e for e in user.client.elements.values()
                             if isinstance(e, ui.column) and "vs-settings-panel" in e.classes), key=lambda e: e.id)
            keys = ["General", "Herramientas y carpetas", "Proyectos nuevos", "Preparación", "Conexión de IA", "Prompts"]
            return (button.props.get("aria-current") == "page"
                    and [e.visible for e in panels] == [k == key for k in keys])

        def dialog_open():
            card = next(e for e in user.client.elements.values()
                        if isinstance(e, ui.card) and "vs-settings-dialog" in e.classes)
            return card.parent_slot.parent.value

        click("Abrir ajustes")
        assert dialog_open() and panel("General")
        field(ui.select, "Tema").value = "light"
        click("Herramientas y carpetas")
        path = field(ui.input, "Carpeta de proyectos")
        path.value = "/tmp/proyectos de prueba"
        click("Proyectos nuevos")
        assert panel("Proyectos nuevos")
        click("Narración")
        element(ui.select, "label", "Variante de inglés").value = "en-GB"
        element(ui.select, "label", "Voz en español").value = "em_alex"
        element(ui.select, "label", "Voz en inglés del Reino Unido").value = "bm_george"
        def speed_for(label):
            voice = element(ui.select, "label", label)
            parent = voice.parent_slot.parent
            return next(e for e in user.client.elements.values()
                        if isinstance(e, ui.number) and e.parent_slot.parent is parent)
        speed_for("Voz en inglés del Reino Unido").value = 1.3
        mode = field(ui.select, "Idioma de narración")
        mode.value = "es"
        fixed_voice = field(ui.select, "Voz predeterminada")
        fixed_speed = field(ui.number, "Velocidad")
        fixed_voice.value, fixed_speed.value = "ef_dora", 1.2
        mode.value = "auto"
        assert element(ui.select, "label", "Voz en español").value == "ef_dora"
        assert speed_for("Voz en español").value == 1.2
        mode.value = "es"
        assert fixed_voice.value == "ef_dora" and fixed_speed.value == 1.2
        mode.value = "auto"
        element(ui.select, "label", "Voz en español").value = "em_alex"
        click("Vídeo")
        field(ui.color_input, "Color de inicio").value = "#123456"
        field(ui.color_input, "Color de final").value = "#654321"
        scale = field(ui.number, "Escala de la línea de tiempo")
        old_scale = scale.value
        scale.value = None
        click("General")
        click("Guardar configuración")
        assert dialog_open() and panel("Proyectos nuevos")
        assert path.value == "/tmp/proyectos de prueba"
        assert field(ui.select, "Tema").value == "light"
        scale.value = old_scale
        field(ui.number, "Volumen de música").value = 35
        click("Prompts")
        click("Perfiles de prompts")
        click("Elegir perfil de prueba")
        click("Preparación")
        assert field(ui.select, "Perfil de sesión").value == "demo-larga"
        click("Herramientas y carpetas")
        assert path.value == "/tmp/proyectos de prueba"
        click("Guardar configuración")
        assert not dialog_open()
        assert app_settings.settings()["paths"]["projects"] == path.value
        assert app_settings.settings()["theme"] == "light"
        assert app_settings.settings()["language"] == "en"
        assert app_settings.settings()["new_project"]["music_volume"] == 0.35
        assert app_settings.settings()["new_project"]["start_color"] == "#123456"
        assert app_settings.settings()["new_project"]["end_color"] == "#654321"
        click("Abrir ajustes")
        click("Proyectos nuevos")
        click("Audio")
        field(ui.number, "Volumen de música").value = 42
        click("Subtítulos")
        field(ui.number, "Tamaño de letra").value = 5
        click("Audio")
        assert field(ui.number, "Volumen de música").value == 42
        click("Subtítulos")
        assert field(ui.number, "Tamaño de letra").value == 5
        click("Cancelar")
        assert app_settings.settings()["new_project"]["music_volume"] == 0.35
        voices = app_settings.settings()["new_project"]["narration_defaults"]
        assert voices["language"] == "auto" and voices["english_variant"] == "en-GB"
        assert voices["voices"]["es"]["voice"] == "em_alex"
        assert app_settings.settings()["preparation"]["session_profile"] == "demo-larga"
        click("Abrir ajustes")
        click("Prompts")
        click("Perfiles de prompts")
        click("Elegir perfil de prueba")
        click("Preparación")
        field(ui.select, "Perfil de sesión").value = "demo-corta"
        click("Guardar configuración")
        assert not dialog_open()
        assert app_settings.settings()["preparation"]["session_profile"] == "demo-corta"
        click("Abrir ajustes")
        click("Herramientas y carpetas")
        path.value = "/tmp/descartar"
        click("Cancelar")
        assert not dialog_open()
        assert app_settings.settings()["paths"]["projects"] == "/tmp/proyectos de prueba"
        click("Abrir ajustes")
        click("Herramientas y carpetas")
        assert path.value == "/tmp/proyectos de prueba"
        click("Prompts")
        click("Editar instrucciones")
        element(ui.textarea, "label", "Instrucción").value = "Instrucción personal de prueba"
        click("Guardar instrucción")
        click("Cerrar")
        click("Cancelar")
        assert app_settings.prompt_settings()["general"] == "Instrucción personal de prueba"
        assert app_settings.settings()["paths"]["projects"] == "/tmp/proyectos de prueba"
        # Un perfil eliminado del catálogo usa el respaldo al abrir y permite guardar.
        updated = {**preferences, "preparation": {**preferences["preparation"], "session_profile": "ausente"}}
        saved = app_settings.save_settings(updated)
        preferences.clear()
        preferences.update(saved)
        click("Abrir ajustes")
        click("Preparación")
        assert field(ui.select, "Perfil de sesión").value == "demo-corta"
        click("General")
        click("Guardar configuración")
        assert not dialog_open()
        assert app_settings.settings()["preparation"]["session_profile"] == "demo-corta"
        user.client.delete()


class SettingsUITests(unittest.TestCase):
    def test_responsive_styles_and_accessible_labels(self):
        from video_studio.settings_ui import SETTINGS_CSS
        from video_studio import app_settings
        self.assertIn("@media (max-width: 700px)", SETTINGS_CSS)
        self.assertIn("overflow-wrap: anywhere", SETTINGS_CSS)
        self.assertIn(".vs-settings-footer", SETTINGS_CSS)
        self.assertIn("grid-template-columns: repeat(2, minmax(0, 1fr))", SETTINGS_CSS)
        for language in ("es", "en"):
            labels = app_settings.language_catalog(language)["labels"]
            for label in ("Herramientas y carpetas", "Proyectos nuevos", "Escala de la línea de tiempo",
                          "Volumen de audio de vídeo", "Guardar configuración"):
                self.assertTrue(labels[label])

    def test_navigation_drafts_profiles_validation_and_save(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as config:
            result = subprocess.run([sys.executable, "-B", str(Path(__file__).resolve())],
                                    cwd=root, env=dict(os.environ, PYTHONPATH=str(root), VIDEO_STUDIO_CONFIG_DIR=config),
                                    capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    asyncio.run(settings_flow())
