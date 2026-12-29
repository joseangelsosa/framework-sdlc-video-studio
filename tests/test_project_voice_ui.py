"""Cliente simulado de NiceGUI para el cambio de voz y el reproductor."""
import asyncio
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import wave


async def voice_and_preview_flow():
    import httpx
    from nicegui import core, ui
    from nicegui.testing.general import prepare_simulation
    from nicegui.testing.user import User
    from nicegui.testing.user_interaction import UserInteraction
    from video_studio.project import Project, Scene
    from video_studio.project_files import SessionWorkspace, editor_state, write_archive
    from video_studio.pronunciation import text_hash
    from video_studio.timeline import Clip, delete_clips
    from video_studio.ui import build_editor
    from test_render_integration import png

    def audio(path, seconds):
        path.parent.mkdir(parents=True, exist_ok=True)
        with wave.open(str(path), "wb") as stream:
            stream.setparams((1, 2, 24000, 0, "NONE", "not compressed"))
            stream.writeframes(b"\0\0" * round(seconds * 24000))

    with tempfile.TemporaryDirectory() as directory:
        folder = Path(directory).resolve()
        fixture = SessionWorkspace()
        source = fixture.path / "source"
        source.mkdir()
        defaults = {"language": "es", "voice": "ef_dora", "speed": .9}
        project = Project("Voz y vista previa", clips=[], narration_defaults=defaults)
        for index, key in enumerate("ABCDEFGH"):
            scene = Scene(id=key, script=f"Guion {key}")
            if key not in ("D", "H"):
                scene.audio = f"{key}.wav"
                audio(source / scene.audio, 2)
                scene.narration = {**defaults, "duration_seconds": 2, "text_sha256": text_hash(scene.script)}
            if key == "A":
                scene.subtitle_cues = [{"start": 10, "end": 40, "text": "Subtítulo editado"}]
                scene.image = "image.png"
                png(source / scene.image, (60, 110, 180))
            if key == "B":
                scene.voice_settings = dict(defaults)
            if key == "F":
                scene.subtitle_cues = [{"start": i * 10, "end": (i + 1) * 10, "text": f"Frase {i}"}
                                       for i in range(3)]
            if key == "E":
                scene.narration = {"imported": True, "duration_seconds": 2}
            project.scenes.append(scene)
            project.clips.append(Clip(key, key, "audio", index * 60, (index + 1) * 60, automatic=False))
        # G conserva imagen y guion tras borrar su voz. H queda sin clips y pendiente.
        project.clips.append(Clip("GI", "G", "image", 360, 420, automatic=False))
        assert delete_clips(project, ["G", "H"])
        target = folder / "fixture.zip"
        write_archive(project, source, editor_state(project, selected="A"), target)
        fixture.close()
        session = SessionWorkspace()
        calls = []

        def generate(scene, root, interpreter, language, voice, speed, progress_path, pronunciations):
            calls.append((scene.id, voice))
            if scene.id == "C" and sum(key == "C" for key, _ in calls) == 1:
                raise RuntimeError("fallo de prueba")
            duration = 1 / 30 if scene.id == "F" and sum(key == "F" for key, _ in calls) == 1 else 3
            scene.audio = f"assets/{scene.id}-new.wav"
            audio(Path(root) / scene.audio, duration)
            scene.narration = {"language": language, "voice": voice, "speed": speed, "duration_seconds": duration,
                               "text_sha256": text_hash(scene.script)}

        def render(project, root, filename, ffmpeg, ffprobe, resolution, preview, progress, cancellation):
            filename = Path(filename)
            filename.parent.mkdir(parents=True, exist_ok=True)
            intermediate = filename.parent / "partial.tmp"
            intermediate.write_bytes(b"mock preview")
            cancellation.publish(intermediate, filename)
            return filename

        with patch("video_studio.ui.SessionWorkspace", return_value=session), \
             patch("video_studio.ui.narration.generate", side_effect=generate), \
             patch("video_studio.ui.render_timeline", side_effect=render):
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
                                   if isinstance(e, ui.button) and (e.props.get(prop) == label
                                   or prop == "aria-label" and e.props.get("data-tip") == label))
                    return UserInteraction(user, {element}, None)

                def has_message(text):
                    return any(isinstance(e, ui.label) and text in e.text for e in user.client.elements.values())

                async def wait_for(condition):
                    for _ in range(160):
                        if condition():
                            return
                        await asyncio.sleep(.05)
                    raise AssertionError(f"Acción sin completar: {calls}, {user.notify.messages}")

                button("Abrir proyecto").click()
                upload = next(e for e in user.client.elements.values() if isinstance(e, ui.upload)
                              and e.props.get("label") == "Seleccionar proyecto ZIP")
                response = await user.http_client.post(upload.props["url"], files={
                    "file": (target.name, target.read_bytes(), "application/zip")})
                assert response.status_code == 200
                await wait_for(lambda: has_message("Proyecto abierto"))
                assert any(isinstance(e, ui.html) and "data-live-plan" in e.content
                           for e in user.client.elements.values())
                root = next(path for path in session.path.iterdir() if path.is_dir())
                button("Configurar colores de inicio y final").click()
                for label, color in (("Color de inicio", "#123456"), ("Color de final", "#654321")):
                    control = max((e for e in user.client.elements.values() if isinstance(e, ui.color_input)
                                   and e.props.get("label") == label), key=lambda e: e.id)
                    control.value = color
                save_colors = max((e for e in user.client.elements.values()
                                   if isinstance(e, ui.button) and e.props.get("label") == "Guardar"),
                                  key=lambda e: e.id)
                UserInteraction(user, {save_colors}, None).click()
                colored = Project.load(root)
                assert (colored.start_color, colored.end_color) == ("#123456", "#654321")
                button("Configurar voz del proyecto").click()
                voice = max((e for e in user.client.elements.values() if isinstance(e, ui.select)
                              and e.props.get("label") == "Voz"), key=lambda e: e.id)
                voice.value = "em_alex"
                button("Guardar selección", "label").click()
                await wait_for(lambda: len(calls) == 5 and has_message("fallo de prueba"))
                assert calls == [("A", "em_alex"), ("B", "ef_dora"), ("C", "em_alex"),
                                 ("D", "em_alex"), ("F", "em_alex")]
                saved = Project.load(root)
                assert saved.narration_defaults["voice"] == "em_alex"
                assert saved.scenes[0].subtitle_cues == [{"start": 15, "end": 60, "text": "Subtítulo editado"}]
                assert saved.scenes[1].voice_settings == defaults
                assert saved.scenes[2].audio == "C.wav"
                assert saved.scenes[4].audio == "E.wav"
                assert saved.scenes[5].audio == "F.wav"
                assert saved.scenes[5].subtitle_cues == project.scenes[5].subtitle_cues
                assert has_message("demasiado corta para conservar todos los subtítulos editados")
                assert [(c.start, c.end) for c in saved.clips] == [(c.start, c.end) for c in project.clips]
                button("Reintentar narraciones pendientes").click()
                await wait_for(lambda: len(calls) == 7 and has_message("F conserva sus tiempos editados"))
                assert calls[-2:] == [("C", "em_alex"), ("F", "em_alex")]
                updated = Project.load(root)
                assert updated.scenes[2].audio == "assets/C-new.wav"
                assert updated.scenes[5].audio == "assets/F-new.wav"
                assert updated.scenes[5].subtitle_cues[-1] == {"start": 30, "end": 45, "text": "Frase 2"}

                # Elegir la misma voz no vuelve a sintetizar.
                button("Configurar voz del proyecto").click()
                candidates = [e for e in user.client.elements.values()
                              if isinstance(e, ui.button) and e.props.get("label") == "Guardar selección"]
                UserInteraction(user, {max(candidates, key=lambda e: e.id)}, None).click()
                await asyncio.sleep(.2)
                assert len(calls) == 7

                def live_player():
                    return next(e for e in user.client.elements.values()
                                if isinstance(e, ui.html) and "data-live-plan" in e.content)

                player = live_player()
                assert "data-live-action" in player.content
                button("Ampliar zoom").click()
                await wait_for(lambda: live_player().id != player.id)
                assert "data-live-action" in live_player().content

                # Simula una eliminación mientras Kokoro trabaja y antes del siguiente bloque.
                from video_studio import narration
                select_live = narration.project_voice_scenes
                current = {}

                def capture_project(project):
                    current["project"] = project
                    return select_live(project)

                def remove_during_synthesis(scene, root, *args):
                    if scene.id == "A":
                        calls.append(("A", "eliminado"))
                        delete_clips(current["project"], ["A", "B"])
                        scene.audio = "assets/descartado.wav"
                        (Path(root) / scene.audio).write_bytes(b"descartado")
                        scene.narration = {"duration_seconds": 3}
                        return
                    return generate(scene, root, *args)

                with (
                    patch("video_studio.ui.narration.project_voice_scenes", side_effect=capture_project),
                    patch("video_studio.ui.narration.generate", side_effect=remove_during_synthesis),
                ):
                    button("Configurar voz del proyecto").click()
                    voice = max((e for e in user.client.elements.values() if isinstance(e, ui.select)
                                 and e.props.get("label") == "Voz"), key=lambda e: e.id)
                    voice.value = "ef_dora"
                    candidates = [e for e in user.client.elements.values()
                                  if isinstance(e, ui.button) and e.props.get("label") == "Guardar selección"]
                    UserInteraction(user, {max(candidates, key=lambda e: e.id)}, None).click()
                    await wait_for(lambda: len(calls) == 11 and
                                   any("D conserva sus tiempos editados" in str(m) for m in user.notify.messages))
                assert [key for key, _ in calls[7:]] == ["A", "C", "D", "F"]
                saved = Project.load(root)
                assert saved.scenes[0].audio == updated.scenes[0].audio
                assert not any(c.id in ("A", "B") for c in saved.clips)
                assert not (root / "assets/descartado.wav").exists()
                user.client.delete()
                await wait_for(lambda: not session.path.exists())


class ProjectVoiceUITests(unittest.TestCase):
    def test_voice_change_regenerates_and_live_preview_remains_available(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as config:
            result = subprocess.run([sys.executable, "-B", str(Path(__file__).resolve())],
                                    cwd=root, env=dict(os.environ, PYTHONPATH=str(root), VIDEO_STUDIO_CONFIG_DIR=config),
                                    capture_output=True, text=True, timeout=40)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    asyncio.run(voice_and_preview_flow())
