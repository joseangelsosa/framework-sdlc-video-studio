"""Ejercita el botón Cancelar mediante eventos reales del cliente NiceGUI simulado."""
import asyncio
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch


async def cancellation_flow():
    import httpx
    from nicegui import core, ui
    from nicegui.testing.general import prepare_simulation
    from nicegui.testing.user import User
    from nicegui.testing.user_interaction import UserInteraction
    from video_studio.operation_progress import reserve_export
    from video_studio.project import Project
    from video_studio.project_files import SessionWorkspace, editor_state, write_archive
    from video_studio.ui import build_editor

    with tempfile.TemporaryDirectory() as directory:
        folder = Path(directory).resolve()
        fixture = SessionWorkspace()
        source = fixture.path / "source"
        source.mkdir()
        model = Project("Cancelar montaje", clips=[])
        archive = folder / "project.zip"
        write_archive(model, source, editor_state(model), archive)
        fixture.close()
        session = SessionWorkspace()
        exports = folder / "exports"
        exports.mkdir()
        existing_export = exports / "previous.mp4"
        existing_export.write_bytes(b"previous result")
        calls = []

        def render(project, root, target, ffmpeg, ffprobe, resolution, preview, progress, cancellation):
            target = Path(target)
            calls.append((target, cancellation))
            if len(calls) in (1, 4):
                target.parent.mkdir(parents=True, exist_ok=True)
                result = target.parent / "result.tmp"
                result.write_bytes(b"completed preview")
                cancellation.publish(result, target)
                return target
            progress(.25, "Montando imágenes")
            for _ in range(500):
                if cancellation.cancelled:
                    progress(.95, "Avance pendiente")
                    time.sleep(.15)
                    cancellation.check()
                time.sleep(.01)
            raise AssertionError("No se recibió la cancelación")

        with patch("video_studio.ui.SessionWorkspace", return_value=session), \
             patch("video_studio.ui.render_timeline", side_effect=render), \
             patch("video_studio.ui.reserve_export", side_effect=lambda directory, title: reserve_export(exports, title)):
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

                def has_label(text):
                    return any(isinstance(e, ui.label) and e.text == text for e in user.client.elements.values())

                async def wait_for(condition):
                    for _ in range(120):
                        if condition():
                            return
                        await asyncio.sleep(.05)
                    raise AssertionError(f"Acción sin completar: {user.notify.messages}")

                cancel = next(e for e in user.client.elements.values()
                              if isinstance(e, ui.button) and e.props.get("icon") == "stop_circle")
                assert not cancel.visible
                button("Abrir proyecto").click()
                upload = next(e for e in user.client.elements.values() if isinstance(e, ui.upload)
                              and e.props.get("label") == "Seleccionar proyecto ZIP")
                response = await user.http_client.post(upload.props["url"], files={
                    "file": (archive.name, archive.read_bytes(), "application/zip")})
                assert response.status_code == 200
                await wait_for(lambda: has_label("Proyecto abierto"))

                button("Generar vista previa").click()
                await wait_for(lambda: has_label("Vista previa preparada"))
                old_preview = calls[0][0]
                assert old_preview.is_file()
                old_player = next(e for e in user.client.elements.values() if isinstance(e, ui.video))
                assert not cancel.visible

                button("Generar vista previa").click()
                await wait_for(lambda: len(calls) == 2 and cancel.visible and cancel.enabled)
                UserInteraction(user, {cancel}, None).click()
                await wait_for(lambda: has_label("Cancelando generación de vídeo…"))
                assert not cancel.enabled
                await wait_for(lambda: has_label("Vista previa cancelada"))
                assert calls[1][1].cancelled and not cancel.visible
                assert old_preview.read_bytes() == b"completed preview"
                assert not calls[1][0].exists()
                assert next(e for e in user.client.elements.values() if isinstance(e, ui.video)).id == old_player.id

                button("Exportar vídeo").click()
                button("Exportar vídeo", "label").click()
                await wait_for(lambda: len(calls) == 3 and cancel.visible and cancel.enabled)
                reservation = calls[2][0]
                assert reservation.exists()
                UserInteraction(user, {cancel}, None).click()
                await wait_for(lambda: has_label("Exportación cancelada"))
                assert not reservation.exists()
                assert existing_export.read_bytes() == b"previous result"
                assert not cancel.visible

                button("Generar vista previa").click()
                await wait_for(lambda: len(calls) == 4 and has_label("Vista previa preparada"))
                assert calls[3][0].is_file()
                assert not cancel.visible
                user.client.delete()
                await wait_for(lambda: not session.path.exists())


class CancelRenderUITests(unittest.TestCase):
    def test_interactive_cancel_button_and_retry(self):
        root = Path(__file__).resolve().parents[1]
        result = subprocess.run([sys.executable, "-B", str(Path(__file__).resolve())],
                                cwd=root, env=dict(os.environ, PYTHONPATH=str(root)),
                                capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    asyncio.run(cancellation_flow())
