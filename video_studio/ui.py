"""Interfaz local de Video Studio."""
from copy import deepcopy
import json
from pathlib import Path

from nicegui import run as background, ui

from video_studio import narration
from video_studio.project import Project, exchange, store_asset
from video_studio.render import render, validate_media


def main():
    state = {"project": None, "directory": None, "busy": False}
    ui.label("Video Studio").classes("text-3xl font-bold")
    ui.label("Montaje local por escenas").classes("text-gray-500")
    directory_input = ui.input("Carpeta del proyecto", value=str(Path.cwd() / "workspace" / "mi-video")).classes("w-full")
    title_input = ui.input("Título del nuevo proyecto", value="Mi vídeo").classes("w-full")
    with ui.expansion("Configuración local").classes("w-full"):
        ffmpeg_input = ui.input("Ejecutable FFmpeg", value="ffmpeg").classes("w-full")
        ffprobe_input = ui.input("Ejecutable FFprobe", value="ffprobe").classes("w-full")
        python_input = ui.input("Python del entorno Kokoro", value=narration.DEFAULT_PYTHON).classes("w-full")

    def notify_error(exc):
        ui.notify(str(exc), type="negative", timeout=8000)

    def save():
        state["project"].save(state["directory"])

    def open_project(create=False):
        if state["busy"]:
            ui.notify("Espera a que termine la operación", type="warning")
            return
        try:
            if not directory_input.value or not directory_input.value.strip():
                raise ValueError("Indica una carpeta de proyecto")
            root = Path(directory_input.value).expanduser().resolve()
            if create:
                if not title_input.value.strip():
                    raise ValueError("Escribe un título")
                if (root / "project.json").exists():
                    raise ValueError("Ya existe un proyecto en esa carpeta")
                project = Project(title_input.value.strip())
                project.add_scene()
                project.save(root)
            else:
                project = Project.load(root)
            state.update(project=project, directory=root)
            editor.refresh()
        except (OSError, ValueError, KeyError, TypeError) as exc:
            notify_error(exc)

    with ui.row():
        ui.button("Crear proyecto", on_click=lambda: open_project(True))
        ui.button("Abrir proyecto", on_click=lambda: open_project(False))

    def change_title(event):
        state["project"].title = event.value
        save()

    def move(scene, offset):
        state["project"].move(scene.id, offset)
        save()
        editor.refresh()

    def remove(scene):
        with ui.dialog() as dialog, ui.card():
            ui.label("¿Eliminar esta escena del proyecto?")
            with ui.row():
                ui.button("Cancelar", on_click=dialog.close)
                def confirm():
                    state["project"].scenes.remove(scene)
                    save()
                    dialog.close()
                    editor.refresh()
                ui.button("Eliminar escena", on_click=confirm, color="negative")
        dialog.open()

    def add_scene():
        state["project"].add_scene()
        save()
        editor.refresh()

    def upload_handler(scene, kind):
        async def receive(event):
            try:
                content = await event.file.read()
                store_asset(state["directory"], scene, kind, event.file.name, content)
                save()
                editor.refresh()
            except (OSError, ValueError) as exc:
                notify_error(exc)
        return receive

    async def synthesize(scene, language, voice, speed):
        if state["busy"]:
            ui.notify("Hay una operación en curso", type="warning")
            return
        project, root = state["project"], state["directory"]
        snapshot = deepcopy(scene)
        previous_audio = scene.audio
        if speed.value is None or not 0.5 <= float(speed.value) <= 2:
            ui.notify("La velocidad debe estar entre 0.5 y 2", type="warning")
            return
        state["busy"] = True
        ui.notify("Generando narración local")
        try:
            await background.io_bound(narration.generate, snapshot, root, python_input.value,
                                      language.value, voice.value, float(speed.value))
            if scene in project.scenes and scene.script == snapshot.script and scene.audio == previous_audio:
                scene.audio, scene.narration = snapshot.audio, snapshot.narration
                project.save(root)
                ui.notify("Narración guardada", type="positive")
            else:
                ui.notify("La escena cambió durante la síntesis. Se conserva el audio actual.", type="warning")
        except (OSError, ValueError, RuntimeError) as exc:
            notify_error(exc)
        finally:
            state["busy"] = False
            editor.refresh()

    async def check_project():
        if state["busy"]:
            return
        state["busy"] = True
        try:
            errors = await background.io_bound(validate_media, deepcopy(state["project"]),
                                               state["directory"], ffprobe_input.value)
            ui.notify("\n".join(errors) if errors else "Entradas válidas",
                      type="negative" if errors else "positive", timeout=10000)
        except (OSError, ValueError, RuntimeError) as exc:
            notify_error(exc)
        finally:
            state["busy"] = False

    async def export_video():
        if state["busy"]:
            return
        project, root = deepcopy(state["project"]), state["directory"]
        target = root / "video.mp4"
        if target.exists():
            ui.notify("video.mp4 ya existe. Muévelo antes de exportar de nuevo.", type="warning")
            return
        state["busy"] = True
        ui.notify("Montando vídeo")
        try:
            await background.io_bound(render, project, root, target, ffmpeg_input.value, ffprobe_input.value)
            ui.notify(f"Vídeo guardado en {target}", type="positive", timeout=10000)
            ui.download(str(target))
        except (OSError, ValueError, RuntimeError) as exc:
            notify_error(exc)
        finally:
            state["busy"] = False

    def export_exchange():
        try:
            target = state["directory"] / "exchange.json"
            target.write_text(json.dumps(exchange(state["project"]), ensure_ascii=False, indent=2), encoding="utf-8")
            ui.download(str(target))
        except OSError as exc:
            notify_error(exc)

    @ui.refreshable
    def editor():
        project = state["project"]
        if project is None:
            return
        ui.separator()
        ui.input("Título", value=project.title, on_change=change_title).classes("w-full")
        ui.label(str(state["directory"])).classes("text-gray-500")
        with ui.row():
            ui.button("Añadir escena", on_click=add_scene)
            ui.button("Validar", on_click=check_project)
            ui.button("Exportar MP4", on_click=export_video)
            ui.button("Exportar contrato", on_click=export_exchange)
        for index, scene in enumerate(project.scenes, 1):
            with ui.card().classes("w-full"):
                ui.label(f"Escena {index}").classes("text-xl font-bold")
                with ui.row():
                    ui.button("↑", on_click=lambda _event, s=scene: move(s, -1))
                    ui.button("↓", on_click=lambda _event, s=scene: move(s, 1))
                    ui.button("Eliminar", on_click=lambda _event, s=scene: remove(s))
                script = ui.textarea("Guion", value=scene.script).classes("w-full")
                ui.label("Prompt de imagen")
                prompt = ui.textarea(value=f"Ilustración para esta escena: {scene.script}. Composición horizontal 16:9, sin texto incrustado.").props("readonly").classes("w-full")
                def update_script(event, s=scene, p=prompt):
                    s.script = event.value
                    p.value = f"Ilustración para esta escena: {s.script}. Composición horizontal 16:9, sin texto incrustado."
                    save()
                script.on_value_change(update_script)
                ui.label(f"Imagen: {scene.image or 'Sin imagen'}")
                ui.upload(label="Importar imagen", on_upload=upload_handler(scene, "image"),
                          auto_upload=True).props("accept=.png,.jpg,.jpeg,.webp")
                ui.label(f"Audio: {scene.audio or 'Sin audio'}")
                ui.upload(label="Importar narración", on_upload=upload_handler(scene, "audio"),
                          auto_upload=True).props("accept=.wav,.mp3,.m4a,.flac,.ogg")
                with ui.expansion("Generar narración con Kokoro").classes("w-full"):
                    language = ui.select(list(narration.VOICES), value="es", label="Idioma")
                    voice = ui.select(list(narration.VOICES["es"]), value="ef_dora", label="Voz")
                    speed = ui.number("Velocidad", value=0.9, min=0.5, max=2, step=0.1)
                    def change_language(event, v=voice, sp=speed):
                        v.options = list(narration.VOICES[event.value])
                        v.value = v.options[0]
                        v.update()
                        sp.value = narration.DEFAULT_SPEED[event.value]
                    language.on_value_change(change_language)
                    async def generate_scene(_event, s=scene, lang=language, v=voice, sp=speed):
                        await synthesize(s, lang, v, sp)
                    ui.button("Generar audio", on_click=generate_scene)

    editor()
    ui.run(host="127.0.0.1", title="Video Studio", reload=False)


if __name__ == "__main__":
    main()
