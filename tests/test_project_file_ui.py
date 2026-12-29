"""Ejercita los controles de archivo con el cliente simulado real de NiceGUI."""
import asyncio
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


async def project_file_flow():
    import httpx
    from nicegui import core, ui
    from nicegui.testing.general import prepare_simulation
    from nicegui.testing.user import User
    from nicegui.testing.user_interaction import UserInteraction
    from video_studio.project import Project
    from video_studio.project_files import SessionWorkspace, editor_state, write_archive
    from video_studio.ui import build_editor

    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder).resolve()
        fixture = SessionWorkspace()
        source = fixture.path / "source"
        source.mkdir()
        project = Project("Prueba abrir y guardar", clips=[], music_volume=.235)
        target = folder / "fixture.zip"
        write_archive(project, source, editor_state(project), target)
        fixture.close()
        session = SessionWorkspace()
        default_directory = folder / "Documents" / "Video Studio"
        from video_studio import app_settings
        app_settings.initialize()
        prefs = app_settings.settings()
        prefs["paths"]["projects"] = str(default_directory)
        app_settings.save_settings(prefs)
        with patch("video_studio.ui.SessionWorkspace", return_value=session), \
             patch("video_studio.project_files.default_project_directory", return_value=default_directory):
            ui.page("/")(build_editor)
            prepare_simulation()
            os.environ["NICEGUI_USER_SIMULATION"] = "true"
            async with core.app.router.lifespan_context(core.app), httpx.AsyncClient(
                transport=httpx.ASGITransport(core.app), base_url="http://test"
            ) as client:
                user = User(client)
                await user.open("/")

                def button(label, prop="aria-label"):
                    element = next(e for e in reversed(list(user.client.elements.values()))
                                   if isinstance(e, ui.button) and (e.props.get(prop) == label
                                   or prop == "aria-label" and e.props.get("data-tip") == label))
                    return UserInteraction(user, {element}, None)

                def field(label):
                    return next(e for e in user.client.elements.values()
                                if isinstance(e, ui.input) and e.props.get("label") == label)

                async def wait_for(condition):
                    for _ in range(100):
                        if condition():
                            return
                        await asyncio.sleep(.05)
                    raise AssertionError(f"Acción sin completar: {user.notify.messages}")

                from video_studio.operation_catalog import PANEL_OPERATIONS
                from video_studio.timeline_view import STYLE_AND_SCRIPT

                def check_cards(active):
                    primary = {"create_ai", "create_images", "create_manual", "open"}
                    for key, spec in PANEL_OPERATIONS.items():
                        card = next(e for e in user.client.elements.values() if isinstance(e, ui.button)
                                    and e.props.get("data-tip") == spec.template)
                        assert card.props.get("icon") == spec.icon
                        assert card.props.get("aria-label") == card.text
                        assert card.enabled == (active or key in primary)
                        assert "vs-panel-card" in card.classes
                    assert "aspect-ratio:1" in STYLE_AND_SCRIPT
                    assert ".vs-create-actions" in STYLE_AND_SCRIPT and ".vs-active-actions" in STYLE_AND_SCRIPT
                    cards = sorted((e for e in user.client.elements.values() if isinstance(e, ui.button)
                                    and e.props.get("data-tip") in {s.template for s in PANEL_OPERATIONS.values()}),
                                   key=lambda e: e.id)
                    assert [e.text for e in cards[4:8]] == ["Guardar", "Música", "Volúmenes", "Voz"]

                check_cards(False)
                button("Información de Video Studio").click()
                await user.should_see("Desarrollador: José Ángel Sosa")
                await user.should_see("Repositorio del proyecto")
                await user.should_see("Código propio: licencia MIT")
                button("Cerrar", "label").click()
                button("Abrir proyecto").click()
                upload = next(e for e in user.client.elements.values()
                              if isinstance(e, ui.upload) and e.props.get("label") == "Seleccionar proyecto ZIP")

                async def upload_zip(path):
                    response = await user.http_client.post(upload.props["url"], files={
                        "file": (path.name, path.read_bytes(), "application/zip")})
                    assert response.status_code == 200, response.text

                await upload_zip(target)
                await wait_for(lambda: field("Título del vídeo").value == project.title)
                check_cards(True)
                root = next(path for path in session.path.iterdir() if path.is_dir())
                button("Configurar volúmenes del proyecto").click()
                def volume(label):
                    return max((e for e in user.client.elements.values() if isinstance(e, ui.slider)
                                and e.props.get("aria-label") == label), key=lambda e: e.id)
                for label, value in (("Volumen de voz", 42), ("Volumen de música", 23),
                                     ("Volumen de audio de vídeo", 61)):
                    volume(label).value = value
                button("Cancelar", "label").click()
                assert Project.load(root).music_volume == .235
                assert Project.load(root).voice_volume == 1
                button("Configurar volúmenes del proyecto").click()
                volume("Volumen de voz").value = 42
                volume("Volumen de audio de vídeo").value = 61
                button("Guardar", "label").click()
                assert Project.load(root).music_volume == .235
                button("Configurar volúmenes del proyecto").click()
                for label, value in (("Volumen de voz", 42), ("Volumen de música", 0),
                                     ("Volumen de audio de vídeo", 100)):
                    volume(label).value = value
                button("Guardar", "label").click()
                updated = Project.load(root)
                assert (updated.voice_volume, updated.music_volume, updated.video_volume) == (.42, 0, 1)
                button("Guardar proyecto").click()
                output = default_directory / (project.title + ".zip")
                assert Path(field("Archivo de proyecto").value) == output
                assert not default_directory.exists()
                button("Guardar", "label").click()
                await wait_for(output.exists)
                assert list(default_directory.iterdir()) == [output]
                await wait_for(lambda: any("Proyecto guardado en" in message for message in user.notify.messages))
                field("Título del vídeo").value = "Prueba editada"
                button("Abrir proyecto").click()
                await user.should_see("Hay cambios sin guardar")
                await user.should_see("Continuar sin guardar")
                assert root.exists()
                button("Continuar sin guardar", "label").click()
                # Un fichero erróneo conserva los cambios y la raíz del proyecto activo.
                invalid = folder / "invalid.zip"
                invalid.write_bytes(b"not a zip")
                await upload_zip(invalid)
                await wait_for(lambda: any("No se pudo abrir" in message for message in user.notify.messages))
                assert field("Título del vídeo").value == "Prueba editada"
                assert root.exists()
                await upload_zip(output)
                await wait_for(lambda: field("Título del vídeo").value == project.title and not root.exists())
                user.client.delete()
                await wait_for(lambda: not session.path.exists())
                assert output.is_file()


class ProjectFileUITests(unittest.TestCase):
    def test_open_save_and_cleanup_interactive_flow(self):
        # NiceGUI mantiene estado global de las páginas; se aísla la simulación del resto de pruebas.
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as config:
            result = subprocess.run([sys.executable, "-B", str(Path(__file__).resolve())],
                                    cwd=root, env=dict(os.environ, PYTHONPATH=str(root), VIDEO_STUDIO_CONFIG_DIR=config),
                                    capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    asyncio.run(project_file_flow())
