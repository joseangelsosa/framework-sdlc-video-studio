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
        project = Project("Prueba abrir y guardar", clips=[])
        target = folder / "fixture.zip"
        write_archive(project, source, editor_state(project), target)
        fixture.close()
        session = SessionWorkspace()
        default_directory = folder / "Documents" / "Video Studio"
        with patch("video_studio.ui.SessionWorkspace", return_value=session), \
             patch("video_studio.ui.default_project_directory", return_value=default_directory), \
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
                    element = next(e for e in user.client.elements.values()
                                   if isinstance(e, ui.button) and e.props.get(prop) == label)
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

                button("Abrir proyecto").click()
                upload = next(e for e in user.client.elements.values()
                              if isinstance(e, ui.upload) and e.props.get("label") == "Seleccionar proyecto ZIP")

                async def upload_zip(path):
                    response = await user.http_client.post(upload.props["url"], files={
                        "file": (path.name, path.read_bytes(), "application/zip")})
                    assert response.status_code == 200, response.text

                await upload_zip(target)
                await wait_for(lambda: field("Título del vídeo").value == project.title)
                root = next(path for path in session.path.iterdir() if path.is_dir())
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
        result = subprocess.run([sys.executable, "-B", str(Path(__file__).resolve())],
                                cwd=root, env=dict(os.environ, PYTHONPATH=str(root)),
                                capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    asyncio.run(project_file_flow())
