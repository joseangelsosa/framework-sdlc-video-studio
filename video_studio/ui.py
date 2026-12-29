"""Editor local de Video Studio."""
import asyncio
from copy import deepcopy
import base64
import json
import logging
import mimetypes
from dataclasses import asdict
from html import escape
from functools import lru_cache
import os
from pathlib import Path
import re
from queue import Empty, SimpleQueue
import tempfile
from uuid import uuid4

from nicegui import run as background, ui

from video_studio import app_settings, content, music, narration, settings_ui
from video_studio.fade_colors import picker_color, stored_color
from video_studio.voice_settings_ui import AutomaticVoices, FixedVoiceDraft
from video_studio.help_center import create_help_center
from video_studio.live_preview import playback_end, playback_plan, prepare_media
from video_studio.edit_history import EditHistory
from video_studio.editor_controls import set_track_volume, zoom_scale
from video_studio.editor_session import current_editor as session_editor, current_hash as session_hash, fingerprint, is_dirty as session_dirty, new_session
from video_studio.image_track import MAX_IMAGE, add_curtain
from video_studio.screen_capture import insert_capture_image, normalize_capture
from video_studio.operation_catalog import APPLICATION_OPERATIONS, Description, FILE_OPERATIONS, PANEL_OPERATIONS, RENDER_OPERATIONS, describe
from video_studio.operation_progress import RenderCancellation, RenderCancelled, reserve_export
from video_studio.pronunciation import from_rows, spoken_text
from video_studio.ripple import toggle_link, toggle_subtitle_link, validate_links
from video_studio.package_import import MAX_ZIP, create_from_package, image_matches
from video_studio import ai_package, session_video, video_preparation, prompt_profiles, profile_cards, transcriptions
from video_studio.openai_creation_ui import open_creation_dialog
from video_studio.text_chat_ui import open_text_chat
from video_studio.project import Project, asset_path, store_asset
from video_studio.project_files import (SessionWorkspace, copy_legacy, editor_state, project_filename,
                                        read_archive, write_archive, new_root)
from video_studio.render import RESOLUTIONS, audio_duration, render_timeline, validate_media
from video_studio.subtitles import Cue, scene_cues, source_duration, estimate_cues, retime_cues, validate_cues
from video_studio.subtitle_image import render_subtitle
from video_studio.timeline import (FPS, append_scene, delete_clips, edit_clip, editor_clips, frames, move_clips,
                                   resize_automatic, sync_music_extent)
from video_studio.timeline_view import STYLE_AND_SCRIPT, timeline_html
from video_studio.video_range import set_automatic, set_boundary
from video_studio.clip_splitting import split_clips
from video_studio.video_clips import (insert_video, dissolve_key, dissolve_enabled,
                                      selected_dissolve_boundary, visual_boundaries)


@lru_cache(maxsize=1024)
def image_route(path):
    from nicegui import app
    return app.add_static_file(local_file=path)


@lru_cache(maxsize=1024)
def preview_route(path):
    """Sirve medios con rangos para que el navegador pueda buscar y reproducir."""
    from nicegui import app
    mime, _ = mimetypes.guess_type(path)
    if mime and mime.startswith("image/"):
        return image_route(path)
    return app.add_media_file(local_file=path)


def build_editor():
    client = ui.context.client
    settings_error = None
    try:
        app_settings.initialize()
        preferences = app_settings.settings()
    except (OSError, ValueError, KeyError, TypeError) as exc:
        settings_error = str(exc)
        preferences = app_settings.read_default("settings.json")
    config_issues = []
    for check in (app_settings.prompt_settings, lambda: app_settings.language_catalog("es"),
                  lambda: app_settings.language_catalog("en")):
        try:
            check()
        except (OSError, ValueError, KeyError, TypeError) as exc:
            config_issues.append(str(exc))

    def language_script(language):
        try:
            labels = app_settings.language_catalog(language)["labels"]
        except (OSError, ValueError, KeyError, TypeError):
            labels = app_settings.read_default(f"languages/{language}.json")["labels"]
        payload = json.dumps([language, labels], ensure_ascii=True).replace("<", chr(92) + "u003c")
        return "window.videoStudioLanguage?.(..." + payload + ");"

    def persist_preferences(updated):
        nonlocal settings_error
        if settings_error:
            notify(settings_error, type="negative", timeout=10000)
            return False
        try:
            saved = app_settings.save_settings(updated, previous=preferences)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            notify(str(exc), type="negative", timeout=10000)
            return False
        preferences.clear()
        preferences.update(saved)
        dark.value = preferences["theme"] == "dark"
        language_button.text = preferences["language"].upper()
        ui.run_javascript(language_script(preferences["language"]))
        open_help.refresh_language()
        return True

    def toggle_theme():
        updated = deepcopy(preferences)
        updated["theme"] = "light" if preferences["theme"] == "dark" else "dark"
        persist_preferences(updated)

    def toggle_language():
        updated = deepcopy(preferences)
        updated["language"] = "en" if preferences["language"] == "es" else "es"
        persist_preferences(updated)

    operation = {"active": False, "cancellation": None}

    def begin_operation(message, measurable=False, cancellation=None):
        operation["active"] = True
        operation["cancellation"] = cancellation
        operation_message.text = message
        operation_bar.value = 0
        operation_bar.props(remove="indeterminate")
        if not measurable:
            operation_bar.props("indeterminate")
        operation_bar.set_visibility(True)
        cancel_button.set_enabled(cancellation is not None)
        cancel_button.set_visibility(cancellation is not None)

    def advance_operation(value, message):
        if operation["cancellation"] is not None and operation["cancellation"].cancelled:
            return
        operation_message.text = message
        operation_bar.props(remove="indeterminate")
        operation_bar.value = max(0, min(1, value))
        operation_bar.set_visibility(True)

    def finish_operation(message):
        operation["active"] = False
        operation["cancellation"] = None
        operation_message.text = message
        operation_bar.set_visibility(False)
        cancel_button.set_visibility(False)

    def cancel_render():
        cancellation = operation["cancellation"]
        if cancellation is not None and cancellation.request():
            cancel_button.set_enabled(False)
            operation_message.text = "Cancelando generación de vídeo…"
            operation_bar.props("indeterminate")

    def notify(message, **kwargs):
        with client:
            if not operation["active"]:
                operation_message.text = str(message)
            ui.notify(message, **kwargs)

    state = new_session()
    history = EditHistory()
    workspace = SessionWorkspace()
    preview_slots = asyncio.Semaphore(2)
    preview_jobs = {}

    async def finish_previews(root):
        jobs = list(preview_jobs.get(root, ()))
        if jobs:
            await asyncio.gather(*jobs, return_exceptions=True)

    async def close_session():
        state["closing"] = True
        cancellation = operation["cancellation"]
        if cancellation is not None:
            cancellation.request()
        while state["busy"]:
            await asyncio.sleep(0.1)
        for root in list(preview_jobs):
            await finish_previews(root)
        await background.io_bound(workspace.close)

    client.on_delete(close_session)
    live_script = "\n".join(Path(__file__).with_name(name).read_text(encoding="utf-8")
                            for name in ("live_audio.js", "native_audio.js", "live_preview.js", "screen_capture.js"))
    ui.add_body_html(STYLE_AND_SCRIPT + """
    <style>
    .vs-live-stage {position:relative; container-type:size; margin:0 auto; background:#000}
    .vs-live-visual {position:absolute; inset:0; width:100%; height:100%; object-fit:contain; display:none; background:#000}
    .vs-live-subtitle {position:absolute; z-index:4; bottom:5%; left:5%; width:90%; text-align:center;
      padding:.4em; line-height:1.25; white-space:pre-wrap; overflow-wrap:anywhere; display:none}
    .vs-live-message {position:absolute; z-index:5; bottom:0; left:0; right:0; text-align:center;
      color:white; background:#111827b8; font-size:12px}
    .vs-live-message:empty {display:none}
    </style>
    <script>""" + live_script + """</script><script>
        window.videoStudioProjectDirty = false;
        window.addEventListener('beforeunload', event => {
            if (window.videoStudioProjectDirty) {
                event.preventDefault();
                event.returnValue = '';
            }
        });
    </script>""")
    localization = Path(__file__).with_name("localize.js").read_text(encoding="utf-8")
    ui.add_body_html("<script>" + localization + "\n" + language_script(preferences["language"]) + "</script>")
    dark = ui.dark_mode(preferences["theme"] == "dark")
    open_help = create_help_center(lambda: preferences["language"])
    def described(button, label):
        text = escape(label, quote=True)
        return button.props(f'data-tip="{text}" aria-label="{text}"')

    def show_about():
        with ui.dialog() as dialog, ui.card():
            ui.label("Video Studio").classes("text-xl font-bold")
            ui.label("Desarrollador: José Ángel Sosa")
            ui.link("Repositorio del proyecto", "https://github.com/joseangelsosa/framework-sdlc-video-studio",
                    new_tab=True)
            ui.label("Código propio: licencia MIT")
            ui.button("Cerrar", on_click=dialog.close)
        dialog.open()

    with ui.element("div").classes("vs-header"):
        ui.label("Video Studio").classes("text-2xl font-bold").style("grid-column:2")
        with ui.row().classes("items-center gap-1").style("grid-column:3"):
            described(ui.button(icon=APPLICATION_OPERATIONS["theme"].icon, on_click=toggle_theme).props("flat round"),
                      APPLICATION_OPERATIONS["theme"].template)
            language_button = ui.button(preferences["language"].upper(), on_click=toggle_language).props("flat round")
            described(language_button, APPLICATION_OPERATIONS["language"].template)
            described(ui.button(icon=APPLICATION_OPERATIONS["settings"].icon, on_click=lambda: open_settings()).props("flat round"),
                      APPLICATION_OPERATIONS["settings"].template)
            described(ui.button(icon=APPLICATION_OPERATIONS["help"].icon, on_click=lambda: open_help()).props("flat round"),
                      APPLICATION_OPERATIONS["help"].template)
            described(ui.button(icon=APPLICATION_OPERATIONS["about"].icon, on_click=show_about).props("flat round"),
                      APPLICATION_OPERATIONS["about"].template)
    if settings_error:
        ui.label(settings_error).classes("text-negative").props("role=alert")
    for issue in config_issues:
        ui.label(issue).classes("text-negative").props("role=alert")

    async def import_image_package(data=None, event=None):
        if state["busy"] or state["closing"]:
            notify("Espera a que termine la operación", type="warning")
            return
        state["busy"] = True
        begin_operation("Importando proyecto ZIP")
        root = None
        try:
            if event is not None:
                data = await event.file.read()
            project, root = await background.io_bound(create_from_package, data, workspace.path)
            await activate(project, root, new=True)
            focus_montage()
            finish_operation("Proyecto creado. Revisa las narraciones de cada bloque.")
            notify("Proyecto creado. Revisa las narraciones de cada bloque.",
                      type="positive", timeout=10000)
        except (OSError, ValueError, TypeError) as exc:
            if root is not None and root != state["root"]:
                await background.io_bound(workspace.release, root)
            finish_operation(str(exc))
            notify(str(exc), type="negative", timeout=10000)
        finally:
            state["busy"] = False
            content_upload.reset()

    async def upload_package(event):
        await import_image_package(event=event)

    openai_dialog = None
    text_chat = None

    def show_text_chat():
        nonlocal text_chat
        if text_chat is None:
            text_chat = open_text_chat(image_prompt, import_image_package)
        else:
            text_chat.refresh_connection()
            text_chat.open()

    def show_openai_dialog():
        nonlocal openai_dialog
        if openai_dialog is None:
            openai_dialog = open_creation_dialog(image_prompt, import_image_package)
        else:
            openai_dialog.open()

    image_profile = {"id": preferences["preparation"]["image_profile"]
                     if preferences["preparation"]["image_profile"] in prompt_profiles.defaults() else "imagenes"}
    with ui.dialog() as zip_dialog, ui.card().classes("w-full max-w-4xl"):
        ui.label("Crear vídeo desde imágenes y guion").classes("text-xl font-bold")
        image_profile_select = ui.select({}, label="Perfil de imágenes y guion",
            on_change=lambda e: select_image_profile(e.value)).classes("w-full")
        with ui.expansion("Instrucciones generales de Video Studio", icon="rule").classes("w-full"):
            image_general = ui.label((prompt_profiles.instructions()["general"] + "\n" + prompt_profiles.instructions()["visual_guidance"])).classes("whitespace-pre-wrap").props("data-vs-user")
        with ui.expansion("Instrucciones específicas del perfil", icon="tune").classes("w-full"):
            image_profile_instructions = ui.label("").classes("whitespace-pre-wrap").props("data-vs-user")
        with ui.expansion("Ver prompt completo que recibirá la IA", icon="description").classes("w-full"):
            image_prompt_preview = ui.textarea("Prompt completo").props("readonly rows=12").classes("w-full")
        with ui.element("div").classes("grid grid-cols-1 md:grid-cols-2 gap-6 w-full"):
            with ui.column().classes("w-full gap-3"):
                ui.label("1. Prepara el contenido con tu IA").classes("text-lg font-semibold")
                ui.button(FILE_OPERATIONS["create_openai"].template, icon=FILE_OPERATIONS["create_openai"].icon,
                          on_click=show_text_chat)
                ui.button(FILE_OPERATIONS["prepare_ai_zip"].template, icon=FILE_OPERATIONS["prepare_ai_zip"].icon,
                          on_click=show_openai_dialog).props("outline")
                ui.label("Copia el prompt y pégalo en tu IA. Responde sus preguntas sobre el vídeo, "
                         "las imágenes y el guion que ya tienes.")
                ui.button("Copiar prompt", icon="content_copy",
                          on_click=lambda: ui.clipboard.write(image_prompt()))
                ui.label("El prompt incluye el formato JSON. También puedes copiarlo por separado.")
                ui.button("Copiar JSON", icon="content_copy",
                          on_click=lambda: ui.clipboard.write(content.example_json())).props("outline")
                ui.label("Cuando tu IA prepare el ZIP con el JSON y las imágenes, descárgalo.")
            with ui.column().classes("w-full gap-3"):
                ui.label("2. Carga el ZIP").classes("text-lg font-semibold")
                ui.label("Selecciona aquí el ZIP descargado para crear el proyecto.")
                content_upload = ui.upload(label="Seleccionar paquete ZIP", on_upload=upload_package, auto_upload=True,
                          max_file_size=MAX_ZIP,
                          on_rejected=lambda: notify("El ZIP supera el límite de 100 MiB", type="negative")
                          ).props("accept=.zip").classes("w-full")
        with ui.row():
            ui.button("Editar perfil", on_click=lambda: edit_card(image_profile["id"])).props("outline")
            ui.button("Nuevo perfil", on_click=lambda: edit_card(mode="images")).props("outline")
            restore_image_button = ui.button("Restaurar perfil original", on_click=lambda: restore_image_profile()).props("flat")
            image_profile_upload = ui.upload(label="Importar perfil de imágenes", auto_upload=True,
                on_upload=lambda e: upload_profile(e, "images"), max_file_size=128 * 1024
                ).props("accept=.json flat").classes("max-w-xs")
            ui.button("Cerrar", on_click=zip_dialog.close).props("flat")

    def image_prompt():
        return prompt_profiles.with_instructions(profiles[image_profile["id"]], content.prompt())

    def refresh_image_preview():
        profile = profiles[image_profile["id"]]
        image_profile_instructions.text = profile["title"] + "\n" + profile["instructions"]
        image_prompt_preview.value = image_prompt()
        restore_image_button.set_enabled(image_profile["id"] in prompt_profiles.defaults())

    def select_image_profile(key):
        if key in profiles and profiles[key]["mode"] == "images":
            image_profile["id"] = key
            refresh_image_preview()

    def open_images_dialog():
        image_general.text = (prompt_profiles.instructions()["general"] + "\n" + prompt_profiles.instructions()["visual_guidance"])
        options = {key: p["title"] for key, p in profiles.items() if p["mode"] == "images"}
        image_profile_select.set_options(options, value=image_profile["id"])
        refresh_image_preview()
        zip_dialog.open()

    def restore_image_profile():
        restore_card(image_profile["id"])
        refresh_image_preview()

    def focus_montage():
        ui.run_javascript("document.querySelector('.vs-timeline-area')?.scrollIntoView({block:'start', behavior:'smooth'})")

    def open_default_guided():
        key = preferences["preparation"]["image_profile"]
        image_profile["id"] = key if key in profiles and profiles[key]["mode"] == "images" else "imagenes"
        open_images_dialog()

    preparation = {"original": None, "original_name": None, "proxy": None, "analysis_name": None,
                   "package": None,
                   "source_id": None, "source_frames": None, "step": 1,
                   "visual_policy": preferences["preparation"]["visual_policy"],
                   "transcript": None, "transcript_name": None, "transcript_bytes": None,
                   "logo": None, "logo_name": None, "references": {}}
    preparation_dir = workspace.path / "preparacion-sesion"

    def show_session_step(step):
        preparation["step"] = step
        session_step2.set_visibility(step >= 2)
        session_step3.set_visibility(step >= 3)
        session_step4.set_visibility(step >= 4)
        if step >= 3:
            session_general.text = (prompt_profiles.instructions()["general"] + "\n" + prompt_profiles.instructions()["visual_guidance"])
            refresh_prompt_preview()

    def clear_session_response():
        previous = preparation["package"]
        if previous:
            previous.unlink(missing_ok=True)
        preparation["package"] = None
        package_status.text = "Sin ZIP seleccionado."
        package_download_status.text = "Descarga el paquete y adjúntalo a tu IA."
        session_package_upload.reset()

    def clear_session_transcript():
        preparation["transcript"] = None
        preparation["transcript_name"] = None
        preparation["transcript_bytes"] = None
        transcript_status.text = "Sin transcripción. La IA puede transcribir el vídeo."
        remove_transcript.set_visibility(False)
        transcript_upload.reset()

    def remove_session_transcript():
        if state["busy"]:
            return
        clear_session_transcript()
        clear_session_response()
        if preparation["step"] >= 3:
            show_session_step(3)

    async def upload_transcript(event):
        if state["busy"] or state["closing"] or preparation["step"] < 3:
            return
        state["busy"] = True
        begin_operation("Leyendo transcripción")
        try:
            data = await event.file.read()
            text = await background.io_bound(transcriptions.read_transcript, event.file.name, data)
            if text is None:
                raise ValueError("No se pudo leer la transcripción.")
            preparation["transcript"] = text
            preparation["transcript_name"] = event.file.name
            preparation["transcript_bytes"] = data
            transcript_status.text = "Transcripción cargada · " + event.file.name
            remove_transcript.set_visibility(True)
            clear_session_response()
            show_session_step(3)
            finish_operation("Transcripción preparada")
        except (OSError, ValueError, RuntimeError) as exc:
            finish_operation(str(exc))
            notify(str(exc), type="negative", timeout=10000)
        finally:
            state["busy"] = False
            transcript_upload.reset()

    def clear_session_logo():
        preparation["logo"] = None
        preparation["logo_name"] = None
        logo_status.text = "Sin logo aportado."
        remove_logo.set_visibility(False)
        logo_upload.reset()

    def remove_session_logo():
        if state["busy"]:
            return
        clear_session_logo()
        clear_session_response()
        if preparation["step"] >= 3:
            show_session_step(3)

    def clear_session_references():
        preparation["references"] = {}
        reference_status.text = "Sin imágenes de referencia."
        remove_references.set_visibility(False)
        reference_upload.reset()

    def remove_session_references():
        if state["busy"]:
            return
        clear_session_references()
        clear_session_response()
        if preparation["step"] >= 3:
            show_session_step(3)

    async def upload_reference(event):
        if state["busy"] or state["closing"] or preparation["step"] < 3:
            return
        try:
            data = await event.file.read()
            name = ai_package.safe_name(event.file.name)
            references = preparation["references"]
            if len(data) > transcriptions.MAX_FILE_SIZE or not image_matches(name, data):
                raise ValueError("Selecciona imágenes PNG, JPG o WebP de hasta 5 MiB.")
            if name in references:
                raise ValueError("Ya hay una imagen de referencia con ese nombre.")
            if len(references) >= 20 or sum(map(len, references.values())) + len(data) > 50 * 1024 ** 2:
                raise ValueError("Se admiten hasta 20 imágenes y 50 MiB en total.")
            references[name] = data
            reference_status.text = "Imágenes de referencia · " + ", ".join(references)
            remove_references.set_visibility(True)
            clear_session_response()
            show_session_step(3)
        except (OSError, ValueError) as exc:
            notify(str(exc), type="negative", timeout=10000)
        finally:
            reference_upload.reset()

    async def upload_logo(event):
        if state["busy"] or state["closing"] or preparation["step"] < 3:
            return
        try:
            data = await event.file.read()
            name = ai_package.safe_name(event.file.name)
            if len(data) > transcriptions.MAX_FILE_SIZE or not image_matches(name, data):
                raise ValueError("Selecciona un logo PNG, JPG o WebP de hasta 5 MiB.")
            preparation["logo"] = data
            preparation["logo_name"] = name
            logo_status.text = "Logo aportado · " + name
            remove_logo.set_visibility(True)
            clear_session_response()
            show_session_step(3)
        except (OSError, ValueError) as exc:
            notify(str(exc), type="negative", timeout=10000)
        finally:
            logo_upload.reset()

    def confirm_session_profile():
        if not preparation["original"]:
            return
        show_session_step(3)

    def compression_status(message, fraction=None):
        compression_message.text = message
        if fraction is None:
            compression_bar.props("indeterminate")
            compression_percent.text = ""
        else:
            compression_bar.props(remove="indeterminate")
            compression_bar.value = max(0, min(1, fraction))
            compression_percent.text = f"{min(100, max(0, int(fraction * 100)))} %"

    async def compress_with_progress(source, output):
        updates = SimpleQueue()
        compression_status("Comprimiendo el vídeo para el análisis…", 0)
        worker = asyncio.create_task(background.io_bound(
            video_preparation.prepare_proxy, source, output, os.path.expanduser(preferences["tools"]["ffmpeg"]), os.path.expanduser(preferences["tools"]["ffprobe"]), progress=updates.put))
        while not worker.done():
            latest = None
            while True:
                try:
                    latest = updates.get_nowait()
                except Empty:
                    break
            if latest is not None:
                compression_status("Comprimiendo el vídeo para el análisis…", latest)
            await asyncio.sleep(0.2)
        await worker
        compression_status("Comprobando el vídeo original…")

    async def save_preparation(event, kind):
        if state["busy"] or state["closing"]:
            notify("Espera a que termine la operación", type="warning")
            return
        if kind == "package" and preparation["step"] < 4:
            notify("Prepara primero el contenido para la IA", type="warning")
            return
        suffix = Path(event.file.name).suffix.lower()
        allowed = {".zip"} if kind == "package" else video_preparation.VIDEO_EXTENSIONS
        if suffix not in allowed:
            notify("Formato de archivo no admitido", type="negative")
            return
        state["busy"] = True
        already_compressed = bool(skip_compression.value)
        begin_operation(("Validando vídeo" if already_compressed else "Preparando copia ligera")
                        if kind == "proxy" else "Cargando archivo")
        should_import = False
        if kind == "proxy":
            compression_title.text = "Preparando el vídeo"
            compression_status("Guardando el vídeo original…")
            compression_dialog.open()
        source = None
        output = None
        try:
            preparation_dir.mkdir(parents=True, exist_ok=True)
            source = preparation_dir / (uuid4().hex + suffix)
            await event.file.save(source)
            if kind == "proxy":
                if already_compressed:
                    compression_status("Comprobando el vídeo sin comprimirlo…")
                destination = preparation_dir / uuid4().hex / video_preparation.proxy_filename(event.file.name)
                output = await video_preparation.prepare_analysis_copy(
                    source, destination, already_compressed, compress_with_progress)
                analysis_name = ai_package.safe_name(event.file.name) if already_compressed else output.name
                from video_studio.video_clips import inspect_video
                source_frames, _ = await background.io_bound(inspect_video, source, os.path.expanduser(preferences["tools"]["ffprobe"]))
                clear_session_response()
                clear_session_transcript()
                clear_session_logo()
                clear_session_references()
                preparation.update(original=source, original_name=event.file.name, proxy=output,
                                   analysis_name=analysis_name,
                                   source_id=uuid4().hex, source_frames=source_frames)
                preparation["visual_policy"] = preferences["preparation"]["visual_policy"]
                visual_policy_radio.value = preparation["visual_policy"]
                proxy_download.set_enabled(True)
                copy_session_prompt.set_enabled(True)
                start_ai.set_enabled(True)
                preparation_status.text = ("Vídeo validado sin recomprimir. Elige el perfil para tu IA."
                    if already_compressed else "Original conservado. Copia ligera preparada.")
                show_session_step(2)
            else:
                previous = preparation[kind]
                if previous:
                    previous.unlink(missing_ok=True)
                preparation[kind] = source
                package_status.text = "Validando e importando el ZIP…"
                should_import = True
            finish_operation("Archivo preparado")
        except Exception as exc:
            if source:
                source.unlink(missing_ok=True)
            if output:
                output.unlink(missing_ok=True)
            finish_operation(str(exc))
            notify(str(exc), type="negative", timeout=10000)
        finally:
            if kind == "proxy":
                compression_dialog.close()
            state["busy"] = False
        if should_import:
            await import_session()

    def download_proxy():
        if preparation["proxy"] and preparation["proxy"].is_file():
            ui.download(str(preparation["proxy"]),
                        filename=preparation["analysis_name"])

    def build_prepared_prompt():
        prompt = prompt_profiles.with_instructions(active_profile["value"],
            session_video.mixed_prompt(preparation["source_id"], preparation["source_frames"], preparation["visual_policy"]),
            visual_policy=preparation["visual_policy"])
        if preparation["logo_name"]:
            prompt += "\nSe adjunta un logo aportado por la persona en la carpeta logo. Comprueba su relación con la grabación.\n"
        if preparation["references"]:
            prompt += ("\nSe adjuntan imágenes de referencia en la carpeta referencias. Úsalas si la prioridad visual lo permite. "
                       "Si usas alguna, inclúyela en el ZIP de respuesta con el nombre indicado en visual.image.\n")
        return transcriptions.with_transcript(prompt, preparation["transcript"])

    def refresh_prompt_preview():
        profile = active_profile["value"]
        specific_instructions.text = profile["title"] + "\n" + profile["instructions"]
        visual_instructions.text = prompt_profiles.instructions()["visual_policies"][preparation["visual_policy"]]["instructions"]
        if preparation["source_id"]:
            prompt_preview.value = build_prepared_prompt()

    def change_visual_policy(key):
        if key not in prompt_profiles.instructions()["visual_policies"] or key == preparation["visual_policy"]:
            return
        preparation["visual_policy"] = key
        if preparation["step"] >= 3:
            clear_session_response()
            show_session_step(3)

    def copy_prepared_prompt():
        if preparation["source_id"] and not state["busy"]:
            ui.clipboard.write(build_prepared_prompt())

    def continue_after_manual():
        if preparation["step"] >= 3 and not state["busy"]:
            show_session_step(4)

    async def prepare_for_ai(variant="bundle"):
        if state["busy"] or preparation["step"] < 3 or not preparation["original"]:
            return
        prompt = build_prepared_prompt()
        proxy = preparation["proxy"]
        name = {"full": ai_package.FULL_PACKAGE, "text": ai_package.TEXT_PACKAGE}.get(
            variant, ai_package.safe_name("VideoStudio-IA-" + Path(preparation["original_name"]).stem + ".zip"))
        destination = preparation_dir / preparation["source_id"] / uuid4().hex / name
        state["busy"] = True
        begin_operation("Preparando paquete para la IA")
        compression_title.text = "Preparando el paquete"
        compression_status("Preparando el paquete para la IA…")
        compression_dialog.open()
        try:
            attachments = (preparation["transcript_bytes"], preparation["transcript_name"],
                           preparation["logo"], preparation["logo_name"], preparation["references"])
            if variant == "bundle":
                result = await background.io_bound(ai_package.write_ai_bundle, destination, proxy, prompt,
                    *attachments, video_name=preparation["analysis_name"])
            else:
                result = await background.io_bound(ai_package.write_ai_package, destination,
                    proxy if variant == "full" else None, prompt, *attachments,
                    video_name=preparation["analysis_name"])
            if result is None:
                raise ValueError("No se pudo preparar el paquete.")
            ui.download(str(result), filename=name)
            package_download_status.text = ("Adjunta la versión completa la primera vez. Para otros perfiles, "
                "descarga la versión sin vídeo y úsala en la misma conversación.")
            show_session_step(4)
            finish_operation("Paquete preparado")
        except (OSError, ValueError, RuntimeError) as exc:
            finish_operation(str(exc))
            notify(str(exc), type="negative", timeout=10000)
        finally:
            compression_dialog.close()
            state["busy"] = False

    async def import_session():
        if state["busy"] or state["closing"]:
            notify("Espera a que termine la operación", type="warning")
            return
        if not preparation["original"] or not preparation["source_id"]:
            notify("Prepara primero el vídeo original", type="warning")
            return
        if not preparation["package"]:
            notify("Selecciona primero el ZIP de sesión", type="warning")
            return
        state["busy"] = True
        begin_operation("Montando sesión de vídeo")
        root = None
        try:
            project, root = await background.io_bound(session_video.create_from_session, preparation["package"],
                                                       workspace.path, os.path.expanduser(preferences["tools"]["ffprobe"]), preparation["original"],
                                                       preparation["source_id"], os.path.expanduser(preferences["tools"]["ffmpeg"]))
            await activate(project, root, new=True)
            focus_montage()
            package_status.text = "Sesión montada sobre el original conservado."
            finish_operation("Sesión creada")
            notify("Sesión creada. Revisa las narraciones y el montaje.", type="positive", timeout=10000)
        except (OSError, ValueError, TypeError, RuntimeError) as exc:
            if root is not None and root != state["root"]:
                await background.io_bound(workspace.release, root)
            finish_operation(str(exc))
            clear_session_response()
            package_status.text = "No se pudo importar el ZIP. Corrígelo y vuelve a subirlo."
            notify(str(exc), type="negative", timeout=10000)
        finally:
            state["busy"] = False

    profiles_valid = True
    try:
        profiles = prompt_profiles.load_profiles()
    except (OSError, ValueError, TypeError) as exc:
        profiles_valid = False
        profiles = prompt_profiles.defaults()
        ui.label(str(exc)).classes("text-negative").props("role=alert")
    default_session = preferences["preparation"]["session_profile"]
    active_profile = {"value": profiles[default_session] if default_session in profiles and
                      profiles[default_session]["mode"] == "session" else profiles["demo-corta"]}
    draft = {"id": None}

    with ui.dialog().props("persistent") as compression_dialog, ui.card().classes("w-full max-w-md").props(
            'data-compression-progress role="status" aria-live="polite"'):
        compression_title = ui.label("Preparando el vídeo").classes("text-xl font-bold")
        compression_message = ui.label("")
        compression_bar = ui.linear_progress(value=0, show_value=False).classes("w-full")
        compression_percent = ui.label("").classes("text-sm")
        ui.label("Espera a que termine la preparación para continuar.").classes("text-sm")

    ui.add_body_html("""<script>
    document.addEventListener('keydown', event => {
      if (!document.querySelector('.q-dialog [data-compression-progress]')) return;
      event.stopImmediatePropagation();
      if ([' ', 'Enter', 'Escape', 'Tab', 'ArrowLeft', 'ArrowRight', 'Delete', 'Backspace'].includes(event.key)) {
        event.preventDefault();
      }
    }, true);
    </script>""")

    with ui.dialog().props("persistent") as session_dialog, ui.card().classes("w-full max-w-6xl max-h-[90vh] overflow-auto"):
        ui.label("Preparar vídeo con tu IA").classes("text-xl font-bold")
        ui.label("1. Prepara el original").classes("text-lg font-semibold")
        ui.label("Sube la grabación. Video Studio conservará el original para editarlo.")
        skip_compression = ui.checkbox("El vídeo ya está comprimido · omitir compresión", value=False)
        ui.label("Elige esta opción antes de subir el archivo si ya está preparado para tu IA. "
                 "Se usará tal cual para el análisis y la edición.").classes("text-sm")
        ui.upload(label="Subir vídeo original", auto_upload=True,
                  on_upload=lambda e: save_preparation(e, "proxy"),
                  max_file_size=video_preparation.MAX_ORIGINAL).props("accept=video/*,.mkv").classes("w-full")
        preparation_status = ui.label("Esperando el vídeo original.")
        with ui.column().classes("w-full") as session_step2:
            ui.separator()
            ui.label("2. Elige el tipo de prompt").classes("text-lg font-semibold")
            ui.label("Elige una tarjeta y confirma el perfil para continuar.")
            step2_cards = ui.column().classes("w-full")
            selected_profile_label = ui.label("")
            ui.button("Confirmar perfil", icon="check", on_click=confirm_session_profile)
        with ui.column().classes("w-full") as session_step3:
            ui.separator()
            ui.label("3. Prepara el contenido para tu IA").classes("text-lg font-semibold")
            ui.label("Prioridad de las imágenes").classes("text-lg font-semibold")
            ui.label("Elige qué recursos debe priorizar la IA al preparar el montaje.")
            visual_policy_radio = ui.radio({key: value["title"] for key, value in prompt_profiles.instructions()["visual_policies"].items()},
                     value=preparation["visual_policy"],
                     on_change=lambda e: change_visual_policy(e.value))
            with ui.expansion("Instrucciones de prioridad visual", icon="visibility").classes("w-full"):
                visual_instructions = ui.label("").classes("whitespace-pre-wrap").props("data-vs-user")
            ui.label("Puedes añadir una transcripción VTT, DOC o DOCX. Máximo 5 MiB.")
            transcript_upload = ui.upload(label="Añadir transcripción opcional", auto_upload=True,
                on_upload=upload_transcript, max_file_size=transcriptions.MAX_FILE_SIZE,
                on_rejected=lambda: notify("Selecciona un archivo VTT, DOC o DOCX de hasta 5 MiB.", type="negative")
                ).props("accept=.vtt,.doc,.docx").classes("w-full")
            transcript_status = ui.label("Sin transcripción. La IA puede transcribir el vídeo.")
            remove_transcript = ui.button("Quitar transcripción", icon="delete",
                                          on_click=remove_session_transcript).props("flat")
            remove_transcript.set_visibility(False)
            ui.label("Puedes añadir imágenes existentes para que la IA valore su uso. Hasta 20 imágenes PNG, JPG o WebP.")
            reference_upload = ui.upload(label="Añadir imagen de referencia", auto_upload=True,
                on_upload=upload_reference, max_file_size=transcriptions.MAX_FILE_SIZE,
                on_rejected=lambda: notify("Selecciona una imagen PNG, JPG o WebP de hasta 5 MiB.", type="negative")
                ).props("accept=.png,.jpg,.jpeg,.webp").classes("w-full")
            reference_status = ui.label("Sin imágenes de referencia.")
            remove_references = ui.button("Quitar todas las referencias", icon="delete",
                                          on_click=remove_session_references).props("flat")
            remove_references.set_visibility(False)
            ui.label("Si tienes el logo de la empresa, puedes adjuntarlo al paquete.")
            logo_upload = ui.upload(label="Añadir logo opcional", auto_upload=True, on_upload=upload_logo,
                max_file_size=transcriptions.MAX_FILE_SIZE,
                on_rejected=lambda: notify("Selecciona un logo PNG, JPG o WebP de hasta 5 MiB.", type="negative")
                ).props("accept=.png,.jpg,.jpeg,.webp").classes("w-full")
            logo_status = ui.label("Sin logo aportado.")
            remove_logo = ui.button("Quitar logo", icon="delete", on_click=remove_session_logo).props("flat")
            remove_logo.set_visibility(False)
            with ui.expansion("Instrucciones generales de Video Studio", icon="rule").classes("w-full"):
                session_general = ui.label((prompt_profiles.instructions()["general"] + "\n" + prompt_profiles.instructions()["visual_guidance"])).classes("whitespace-pre-wrap").props("data-vs-user")
            with ui.expansion("Instrucciones específicas del perfil", icon="tune").classes("w-full"):
                specific_instructions = ui.label("").classes("whitespace-pre-wrap").props("data-vs-user")
            with ui.expansion("Ver prompt completo que recibirá la IA", icon="description").classes("w-full"):
                prompt_preview = ui.textarea("Prompt completo").props("readonly rows=12").classes("w-full")
            ui.label("El contenedor incluye dos ZIP, con vídeo y sin vídeo. Usa el segundo en la misma "
                     "conversación para probar otros perfiles sin volver a subir la grabación.")
            with ui.row():
                start_ai = ui.button("Descargar paquete para la IA", icon=FILE_OPERATIONS["download_ai_bundle"].icon,
                                     on_click=lambda: prepare_for_ai())
                start_ai.set_enabled(False)
                proxy_download = ui.button("Descargar vídeo de análisis", icon="download", on_click=download_proxy).props("outline")
                proxy_download.set_enabled(False)
                copy_session_prompt = ui.button("Copiar prompt", icon="content_copy", on_click=copy_prepared_prompt).props("outline")
                copy_session_prompt.set_enabled(False)
            with ui.row():
                full_download = ui.button("Descargar ZIP con vídeo", icon=FILE_OPERATIONS["download_ai_full"].icon,
                    on_click=lambda: prepare_for_ai("full")).props("outline")
                text_download = ui.button("Descargar ZIP sin vídeo", icon=FILE_OPERATIONS["download_ai_text"].icon,
                    on_click=lambda: prepare_for_ai("text")).props("outline")
            package_download_status = ui.label("Descarga el paquete y adjúntalo a tu IA.")
            ui.button("Continuar con archivos separados", on_click=continue_after_manual).props("flat")
        with ui.column().classes("w-full") as session_step4:
            ui.separator()
            ui.label("4. Carga la respuesta").classes("text-lg font-semibold")
            ui.label("El ZIP contiene session.json, las cortinillas y las imágenes generadas que use el montaje. No necesita vídeo.")
            ui.label("La app extrae las capturas del original y usa sus clips según los tiempos del JSON.")
            session_package_upload = ui.upload(label="Seleccionar ZIP de sesión", auto_upload=True,
                      on_upload=lambda e: save_preparation(e, "package"),
                      max_file_size=session_video.MAX_SESSION_ZIP).props("accept=.zip").classes("w-full")
            package_status = ui.label("Sin ZIP seleccionado.")
        with ui.row():
            ui.button("Salir de la preparación", on_click=lambda: session_dialog.close() if not state["busy"] else None).props("flat")
    show_session_step(1)

    def refresh_cards():
        session_profiles = {key: p for key, p in profiles.items() if p["mode"] == "session"}
        for container, context in ((hub_cards, "hub"), (step2_cards, "session")):
            container.clear()
            with container:
                profile_cards.render_cards(session_profiles, active_profile["value"]["id"],
                    lambda key, context=context: choose_card(key, context), copy_card, edit_card,
                    export_card, restore_card, prompt_profiles.defaults())
        selected_profile_label.text = "Perfil elegido · " + active_profile["value"]["title"]
        refresh_profile_manager()

    def select_profile(item):
        if active_profile["value"] != item and preparation["step"] >= 3:
            clear_session_response()
            show_session_step(2)
        active_profile["value"] = item

    def persist_card(item):
        if not profiles_valid:
            raise ValueError("Corrige el catálogo local de perfiles antes de guardar")
        current = prompt_profiles.load_profiles()
        key = item["id"]
        if current.get(key) != profiles.get(key) and current.get(key) != item:
            raise ValueError("El perfil cambió en otra pestaña. Vuelve a abrir la aplicación.")
        updated = {**current, key: item}
        prompt_profiles.save_profiles(updated)
        profiles.clear()
        profiles.update(updated)
        if active_profile["value"]["id"] == item["id"]:
            select_profile(item)
        refresh_cards()

    def choose_card(key, context):
        item = profiles[key]
        if item["mode"] != "session":
            return
        select_profile(item)
        refresh_cards()
        if context == "hub":
            if preparation["original"]:
                clear_session_response()
                show_session_step(2)
            hub_dialog.close()
            session_dialog.open()
        else:
            notify("Perfil elegido · " + item["title"], type="positive")

    def open_session_hub():
        if not preparation["original"]:
            key = preferences["preparation"]["session_profile"]
            select_profile(profiles[key] if key in profiles and profiles[key]["mode"] == "session" else profiles["demo-corta"])
            refresh_cards()
        hub_dialog.open()

    def copy_card(key):
        try:
            copied = prompt_profiles.copy_profile(profiles[key], profiles)
            persist_card(copied)
            select_profile(copied)
            refresh_cards()
            notify("Perfil copiado · " + copied["title"], type="positive")
        except (OSError, ValueError, TypeError) as exc:
            notify(str(exc), type="negative")

    def edit_card(key=None, mode="session", context=None):
        item = profiles.get(key)
        draft["id"] = key
        draft["context"] = context
        profile_title.value = item["title"] if item else ""
        profile_mode.value = item["mode"] if item else mode
        profile_mode.set_enabled(False)
        profile_instructions.value = item["instructions"] if item else ""
        edit_profile_dialog.open()

    def save_card():
        try:
            key = draft["id"]
            if key:
                item = prompt_profiles.validate_profile(dict(id=key, title=profile_title.value,
                    mode=profiles[key]["mode"], instructions=profile_instructions.value))
            else:
                item = prompt_profiles.new_profile(profile_title.value, profile_mode.value, profile_instructions.value)
            persist_card(item)
            if item["mode"] == "images" and draft.get("context") != "settings":
                image_profile["id"] = item["id"]
                open_images_dialog()
            edit_profile_dialog.close()
            notify("Perfil guardado", type="positive")
        except (OSError, ValueError, TypeError) as exc:
            notify(str(exc), type="negative")

    def restore_card(key):
        original = prompt_profiles.defaults().get(key)
        if original:
            try:
                persist_card(original)
                notify("Perfil original restaurado", type="positive")
            except (OSError, ValueError, TypeError) as exc:
                notify(str(exc), type="negative")

    def export_card(key):
        ui.download(prompt_profiles.export_profile(profiles[key]), filename=key + ".json")

    async def upload_profile(event, mode="session"):
        try:
            item = prompt_profiles.import_profile(json.loads((await event.file.read()).decode("utf-8-sig")))
            if item["mode"] != mode:
                raise ValueError("El perfil pertenece a otro flujo de creación.")
            persist_card(item)
            if mode == "images":
                image_profile["id"] = item["id"]
                open_images_dialog()
            notify("Perfil importado", type="positive")
        except (OSError, ValueError, TypeError, UnicodeError) as exc:
            notify(str(exc), type="negative")
        finally:
            (image_profile_upload if mode == "images" else profile_upload).reset()

    with ui.dialog() as hub_dialog, ui.card().classes("w-full max-w-6xl max-h-[90vh] overflow-auto"):
        ui.label("Editar vídeo con prompt de IA").classes("text-xl font-bold")
        ui.label("Elige el tipo de grabación que quieres editar. Cada perfil incluye instrucciones para tu IA.")
        hub_cards = ui.column().classes("w-full")
        with ui.row().classes("items-center"):
            ui.button("Nuevo perfil", icon="add", on_click=lambda: edit_card())
            profile_upload = ui.upload(label="Importar perfil JSON", auto_upload=True, on_upload=upload_profile,
                                       max_file_size=128 * 1024).props("accept=.json flat").classes("max-w-xs")
            ui.button("Cerrar", on_click=hub_dialog.close).props("flat")

    with ui.dialog() as edit_profile_dialog, ui.card().classes("w-full max-w-xl"):
        ui.label("Editar perfil de comportamiento").classes("text-xl font-bold")
        profile_title = ui.input("Nombre del perfil").classes("w-full")
        profile_mode = ui.select({"session": "Grabación de sesión", "images": "Imágenes y guion"},
                                 value="session", label="Tipo de contenido").classes("w-full")
        profile_instructions = ui.textarea("Instrucciones para la IA").props("autogrow").classes("w-full")
        ui.label("La aplicación añade las reglas del contrato al copiar el prompt.")
        with ui.row():
            ui.button("Guardar perfil", on_click=save_card)
            ui.button("Cancelar", on_click=edit_profile_dialog.close).props("flat")

    def set_default_profile(key):
        item = profiles[key]
        updated = deepcopy(preferences)
        field = "image_profile" if item["mode"] == "images" else "session_profile"
        updated["preparation"][field] = key
        if persist_preferences(updated):
            refresh_profile_manager()
            notify("Perfil elegido · " + item["title"], type="positive")

    def copy_managed_profile(key):
        try:
            copied = prompt_profiles.copy_profile(profiles[key], profiles)
            persist_card(copied)
            notify("Perfil copiado · " + copied["title"], type="positive")
        except (OSError, ValueError, TypeError) as exc:
            notify(str(exc), type="negative")

    def refresh_profile_manager():
        for container, mode, field in ((managed_images, "images", "image_profile"),
                                       (managed_sessions, "session", "session_profile")):
            container.clear()
            with container:
                profile_cards.render_cards(
                    {k: p for k, p in profiles.items() if p["mode"] == mode},
                    preferences["preparation"][field], set_default_profile, copy_managed_profile,
                    lambda key: edit_card(key, context="settings"), export_card, restore_card,
                    prompt_profiles.defaults())

    with ui.dialog() as profile_manager, ui.card().classes("w-full max-w-6xl max-h-[90vh] overflow-auto"):
        ui.label("Perfiles de prompts").classes("text-xl font-bold")
        ui.label("Imágenes y guion").classes("text-lg font-semibold")
        managed_images = ui.column().classes("w-full")
        ui.button("Nuevo perfil", on_click=lambda: edit_card(mode="images", context="settings")).props("outline")
        ui.label("Grabación de sesión").classes("text-lg font-semibold")
        managed_sessions = ui.column().classes("w-full")
        ui.button("Nuevo perfil", on_click=lambda: edit_card(mode="session", context="settings")).props("outline")
        ui.button("Cerrar", on_click=profile_manager.close).props("flat")

    def open_profile_manager():
        refresh_profile_manager()
        profile_manager.open()

    refresh_cards()
    open_settings = settings_ui.create_settings_dialog(
        preferences, persist_preferences, profiles, open_profile_manager, open_help, notify)

    def error(exc):
        notify(str(exc), type="negative", timeout=10000)

    def description(operation, **context):
        return describe(operation, state["project"], **context)

    def current_editor():
        return session_editor(state)

    def current_hash():
        return session_hash(state)

    def is_dirty():
        return session_dirty(state)

    def update_dirty():
        ui.run_javascript(f"window.videoStudioProjectDirty = {str(is_dirty()).lower()};")

    def save_working():
        state["project"].save(state["root"], current_editor())
        update_dirty()

    def save(operation, **context):
        entry = operation if isinstance(operation, Description) else description(operation, **context)
        save_working()
        if history.record(state["project"], entry.text, entry.icon):
            history_panel.refresh()
        player.refresh()
        update_status()

    def update_status():
        project = state["project"]
        if project is None:
            return
        status.text = "Vista previa en vivo"
        status.update()

    async def activate(project, root, new=False, editor_values=None, saved=False, initial_media=True):
        if new:
            app_settings.new_project(project, preferences)
        if new and initial_media:
            try:
                await background.io_bound(music.prepare_default, project, root, os.path.expanduser(preferences["tools"]["ffprobe"]))
            except (OSError, ValueError, RuntimeError) as exc:
                notify(f"No se pudo preparar la música local. Importa otro audio desde el selector. {exc}",
                       type="warning", timeout=10000)
        defaults = preferences["new_project"]
        values = editor_values if editor_values is not None else editor_state(
            project, project.scenes[0].id if project.scenes else None,
            scale=defaults["scale"] if new else 70, resolution=defaults["resolution"] if new else "720p")
        await background.io_bound(project.save, root, values)
        previous_root = state["root"]
        state.update(project=project, root=root, **values, saved_hash=None, save_path=None,
                     track_token=uuid4().hex)
        if saved:
            state["saved_hash"] = current_hash()
        history.reset(project)
        ui.run_javascript("window.videoStudioTimelineReset?.()")
        editor.refresh()
        details.refresh()
        zip_dialog.close()
        session_dialog.close()
        open_dialog.close()
        update_dirty()
        update_status()
        if previous_root != root:
            await finish_previews(previous_root)
            try:
                await background.io_bound(workspace.release, previous_root)
            except OSError as exc:
                notify(f"No se pudo limpiar la carpeta anterior: {exc}", type="warning")
        if new:
            schedule_narration(project)

    async def create_video_project():
        if state["busy"] or state["closing"]:
            return
        root = new_root(workspace.path)
        title = "My video" if preferences["language"] == "en" else "Mi vídeo"
        await activate(Project(title, clips=[]), root, new=True, initial_media=False)

    def schedule_narration(project):
        async def generate_pending():
            if state["project"] is project and not state["busy"] and not state["closing"]:
                pending = [scene for scene in narration.live_narration_scenes(project) if not scene.audio]
                if pending:
                    await generate_scenes(pending)
        with client:
            ui.timer(0.1, generate_pending, once=True)

    def choose_project(action):
        if state["busy"] or state["closing"]:
            notify("Espera a que termine la operación", type="warning")
            return
        if not is_dirty():
            action()
            return
        with ui.dialog() as dialog, ui.card().classes("w-full max-w-md"):
            ui.label("Hay cambios sin guardar").classes("text-lg font-bold")
            ui.label("Si abres otro proyecto, se eliminará la copia temporal del montaje actual. "
                     "Cancela y guarda el proyecto si quieres conservarlo.")
            def proceed():
                dialog.close()
                action()
            with ui.row():
                ui.button("Cancelar", on_click=dialog.close).props("flat")
                ui.button("Continuar sin guardar", on_click=proceed, color="negative")
        dialog.open()

    async def open_saved_project(source, legacy=False):
        if state["busy"] or state["closing"]:
            notify("Espera a que termine la operación", type="warning")
            return
        state["busy"] = True
        begin_operation("Abriendo proyecto")
        temporary = None
        root = None
        try:
            if legacy:
                project, root, values = await background.io_bound(copy_legacy, source, workspace.path, os.path.expanduser(preferences["tools"]["ffprobe"]))
            else:
                temporary = workspace.path / (uuid4().hex + ".zip")
                await source.save(temporary)
                project, root, values = await background.io_bound(read_archive, temporary, workspace.path)
            await activate(project, root, editor_values=values, saved=not legacy)
            finish_operation("Proyecto abierto")
        except (OSError, ValueError, KeyError, TypeError, RuntimeError) as exc:
            if root is not None and root != state["root"]:
                await background.io_bound(workspace.release, root)
            finish_operation(str(exc))
            error(exc)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
            if operation["active"]:
                finish_operation("Apertura interrumpida")
            state["busy"] = False

    with ui.dialog() as open_dialog, ui.card().classes("w-full max-w-lg"):
        ui.label("Abrir proyecto").classes("text-xl font-bold")
        async def open_uploaded(event):
            try:
                await open_saved_project(event.file)
            finally:
                project_upload.reset()
        project_upload = ui.upload(label="Seleccionar proyecto ZIP", auto_upload=True,
                                   on_upload=open_uploaded).props("accept=.zip").classes("w-full")
        with ui.expansion("Abrir un proyecto anterior de Video Studio").classes("w-full"):
            legacy_source = ui.input("Ruta del project.json o su carpeta").classes("w-full")
            async def open_legacy():
                if not legacy_source.value.strip():
                    error("Indica el archivo project.json de un proyecto anterior")
                    return
                await open_saved_project(legacy_source.value.strip(), legacy=True)
            ui.button("Abrir proyecto anterior", on_click=open_legacy).props("flat")
        ui.button("Cancelar", on_click=open_dialog.close).props("flat")

    def save_project_dialog():
        project = state["project"]
        if project is None or state["busy"] or state["closing"]:
            return
        project_directory = Path(preferences["paths"]["projects"]).expanduser()
        suggested = state["save_path"] or project_directory / project_filename(project.title)
        with ui.dialog() as dialog, ui.card().classes("w-full max-w-xl"):
            ui.label("Guardar proyecto").classes("text-xl font-bold")
            ui.label("Se guardará un ZIP con el montaje y todos sus recursos.")
            destination = ui.input("Archivo de proyecto", value=str(suggested)).classes("w-full")
            overwrite = ui.checkbox("Reemplazar otro archivo si ya existe")
            async def persist():
                if state["project"] is not project or state["busy"] or state["closing"]:
                    return
                state["busy"] = True
                begin_operation("Guardando proyecto")
                try:
                    if not destination.value.strip():
                        raise ValueError("Indica el archivo de destino")
                    target = Path(destination.value).expanduser().resolve()
                    if target.is_relative_to(workspace.path):
                        raise ValueError("Elige un destino fuera del espacio temporal")
                    if target.parent == project_directory.resolve():
                        target.parent.mkdir(parents=True, exist_ok=True)
                    model, values, stamp = deepcopy(project), current_editor(), current_hash()
                    replace = target == state["save_path"] or overwrite.value
                    path = await background.io_bound(write_archive, model, state["root"], values, target, replace)
                    state.update(saved_hash=stamp, save_path=path)
                    update_dirty()
                    dialog.close()
                    finish_operation(f"Proyecto guardado en {path}")
                    notify(f"Proyecto guardado en {path}", type="positive")
                except (OSError, ValueError, TypeError, RuntimeError) as exc:
                    finish_operation(str(exc))
                    error(exc)
                finally:
                    if operation["active"]:
                        finish_operation("Guardado interrumpido")
                    state["busy"] = False
            with ui.row():
                ui.button("Guardar", icon="save", on_click=persist)
                ui.button("Cancelar", on_click=dialog.close).props("flat")
        dialog.open()

    status = ui.label("Sin proyecto").classes("text-amber-600")
    status.set_visibility(False)

    def selected_scene():
        project = state["project"]
        return next((s for s in project.scenes if s.id == state["selected"]), None) if project else None

    def select_event(event):
        project = state["project"]
        if not project:
            return
        available = {c.id: c for c in editor_clips(project)}
        ids = event.args.get("ids", [])
        if not isinstance(ids, list):
            return
        state["selected_ids"] = [i for i in ids if i in available]
        primary = event.args.get("primary")
        clip = available.get(primary) if primary in state["selected_ids"] else None
        state["selected"] = clip.scene_id if clip else None
        save_working()
        details.refresh()

    def open_event(event):
        project = state["project"]
        clip = next((c for c in editor_clips(project) if c.id == event.args.get("id")), None) if project else None
        if clip:
            if clip.kind == "video_audio":
                video_audio_dialog(clip.id)
                return
            if clip.kind == "video":
                state["selected"] = clip.scene_id
                notify("Clip de vídeo seleccionado")
                return
            if clip.kind == "music":
                music_dialog()
                return
            state["selected"] = clip.scene_id
            save_working()
            if clip.kind == "subtitle":
                subtitles_dialog()
                return
            details.refresh()
            details_dialog.open()

    def mark_event(event):
        project = state["project"]
        frame = event.args.get("frame")
        if ("token" in event.args and (event.args["token"] != state["track_token"]
                or not project or event.args.get("revision") != fingerprint(project))):
            return
        if project and type(frame) is int and frame >= 0:
            project.playhead_frame = frame
            save_working()

    def live_frame(event):
        project = state["project"]
        data = event.args
        if (project and data.get("token") == state["track_token"]
                and data.get("revision") == fingerprint(project)
                and type(data.get("frame")) is int
                and 0 <= data["frame"] <= playback_end(project)):
            project.playhead_frame = data["frame"]
            save_working()

    async def live_prepare(event):
        project, root = state["project"], state["root"]
        data = event.args
        token, revision, clip_id = data.get("token"), data.get("revision"), data.get("id")
        if not project or state["closing"] or token != state["track_token"] or revision != fingerprint(project):
            return
        url = None
        snapshot = deepcopy(project)
        async def convert():
            async with preview_slots:
                if state["closing"] or state["project"] is not project or revision != fingerprint(project):
                    return None
                return await background.io_bound(prepare_media, snapshot, root, clip_id, os.path.expanduser(preferences["tools"]["ffmpeg"]))

        job = asyncio.create_task(convert())
        jobs = preview_jobs.setdefault(root, set())
        jobs.add(job)
        try:
            path = await job
            if path and state["project"] is project and revision == fingerprint(project):
                url = preview_route(str(path))
        except (OSError, ValueError, RuntimeError) as exc:
            logging.getLogger(__name__).warning("No se pudo preparar el clip de vista previa %s: %s", clip_id, exc)
        finally:
            jobs.discard(job)
            if not jobs:
                preview_jobs.pop(root, None)
        if not state["closing"] and state["project"] is project and token == state["track_token"]:
            with client:
                args = json.dumps([token, revision, clip_id, url])
                ui.run_javascript(f"window.videoStudioLive?.prepared(...{args})")

    def move_event(event):
        if not state["project"]:
            return
        try:
            from video_studio.ripple import move_with_feedback
            project = state["project"]
            ids, delta = event.args["ids"], event.args["delta"]
            move_with_feedback(project, ids, delta)
            save("move", clip_ids=ids)
        except (ValueError, KeyError, TypeError) as exc:
            error(exc)
        tracks.refresh()

    def link_event(event):
        project = state["project"]
        scene = next((s for s in project.scenes if s.id == event.args.get("scene")), None) if project else None
        if scene:
            scene.linked = not scene.linked
            if not scene.linked:
                project.block_links = [pair for pair in project.block_links or [] if scene.id not in pair]
            else:
                try:
                    validate_links(project)
                except ValueError as exc:
                    scene.linked = False
                    error(exc)
                    return
            save("link_pair" if scene.linked else "unlink_pair", scene_ids=[scene.id])
            tracks.refresh()

    def block_link_event(event):
        project = state["project"]
        if not project:
            return
        try:
            was_linked = [event.args["left"], event.args["right"]] in project.block_links
            toggle_link(project, event.args["left"], event.args["right"])
            save("unlink_blocks" if was_linked else "link_blocks",
                 scene_ids=[event.args["left"], event.args["right"]])
        except (ValueError, KeyError, TypeError) as exc:
            error(exc)
        tracks.refresh()

    def subtitle_link_event(event):
        project = state["project"]
        if not project or state["busy"]:
            return
        try:
            voice_id = event.args["id"]
            linked = toggle_subtitle_link(project, voice_id)
            save("link_subtitle" if linked else "unlink_subtitle", clip_ids=["subtitle:" + voice_id])
        except (ValueError, KeyError, TypeError) as exc:
            error(exc)
        tracks.refresh()

    def edit_event(event):
        if not state["project"]:
            return
        try:
            edit_clip(state["project"], event.args["id"], event.args["start"], event.args["end"], event.args["offset"])
            save("trim", clip_ids=[event.args["id"]])
        except (ValueError, KeyError, TypeError) as exc:
            error(exc)
        tracks.refresh()
        details.refresh()

    def split_event(event):
        project = state["project"]
        if not project or state["busy"]:
            return
        ids = event.args.get("ids") or state["selected_ids"]
        try:
            skipped = split_clips(project, ids, project.playhead_frame)
            save("split", clip_ids=ids)
            state["selected_ids"] = []
            if skipped:
                notify("Algunos clips enlazados no atraviesan la marca", type="warning")
            tracks.refresh()
            details.refresh()
        except (ValueError, KeyError, TypeError) as exc:
            error(exc)

    def toggle_dissolve(boundary=None):
        project = state["project"]
        if not project or state["busy"]:
            return
        if boundary is None:
            pair = selected_dissolve_boundary(project, state["selected_ids"], project.playhead_frame)
        else:
            pair = next(((a, b) for a, b in visual_boundaries(project)
                         if (a.id, b.id) == boundary), None)
        if not pair:
            notify("Selecciona el visual derecho de una frontera contigua o coloca el cursor en ella", type="warning")
            return
        a, b = pair
        enabled = not dissolve_enabled(project, a, b)
        project.dissolves[dissolve_key(a, b)] = enabled
        save("dissolve", clip_ids=[a.id, b.id])
        tracks.refresh()
        notify("Disolución activada en la frontera" if enabled else "Disolución desactivada en la frontera")

    def dissolve_boundary_event(event):
        toggle_dissolve((event.args.get("left"), event.args.get("right")))

    def video_audio_dialog(clip_id):
        project = state["project"]
        if not project or state["busy"]:
            return
        settings = project.video_audio_controls.get(clip_id, {})
        with ui.dialog() as dialog, ui.card():
            ui.label("Audio del clip de vídeo")
            enabled = ui.checkbox("Activado", value=settings.get("enabled", True))
            volume = ui.slider(min=0, max=100, step=1, value=round(settings.get("volume", 1) * 100))
            ui.label().bind_text_from(volume, "value", backward=lambda v: f"Volumen {v:.0f}%")
            def apply():
                if state["project"] is project and not state["busy"]:
                    project.video_audio_controls[clip_id] = {"enabled": enabled.value, "volume": volume.value / 100}
                    save("video_audio", clip_ids=[clip_id])
                    tracks.refresh()
                dialog.close()
            ui.button("Guardar", on_click=apply)
            ui.button("Cancelar", on_click=dialog.close).props("flat")
        dialog.open()

    ui.on("vs_drop_error", lambda event: notify(event.args.get("message", "Error de carga"), type="negative"))
    ui.on("vs_split", split_event)
    ui.on("vs_selection", select_event)
    ui.on("vs_open", open_event)
    ui.on("vs_mark", mark_event)
    ui.on("vs_live_frame", live_frame)
    ui.on("vs_live_prepare", live_prepare)
    ui.on("vs_move", move_event)
    ui.on("vs_link", link_event)
    ui.on("vs_subtitle_link", subtitle_link_event)
    ui.on("vs_block_link", block_link_event)
    ui.on("vs_dissolve_boundary", dissolve_boundary_event)
    ui.on("vs_edit", edit_event)

    def delete_event(event):
        project = state["project"]
        if not project or state["busy"]:
            return
        ids = event.args.get("ids")
        if not isinstance(ids, list) or not all(isinstance(i, str) for i in ids):
            return
        entry = description("delete", clip_ids=ids)
        if delete_clips(project, ids):
            state["selected_ids"] = []
            state["selected"] = None
            save(entry)
            tracks.refresh()
            details.refresh()
            player.refresh()

    def restore_history(index):
        project = state["project"]
        if not project or state["busy"] or type(index) is not int:
            return
        if history.restore(project, index):
            state["selected_ids"] = []
            state["selected"] = None
            save_working()
            details_dialog.close()
            editor.refresh()
            update_status()

    def history_event(event):
        direction = event.args.get("direction")
        if direction == "undo":
            restore_history(history.cursor - 1)
        elif direction == "redo":
            restore_history(history.cursor + 1)

    ui.on("vs_delete", delete_event)
    ui.on("vs_history", history_event)

    @ui.refreshable
    def history_panel():
        with ui.element("div").classes("vs-history-heading"):
            ui.label("Historial").classes("font-semibold")
            with ui.row().classes("gap-1"):
                undo = ui.button(icon="undo", on_click=lambda: restore_history(history.cursor - 1))
                described(undo.props("flat round dense"), "Deshacer (Ctrl/Command+Z)")
                undo.set_enabled(history.cursor > 0)
                redo = ui.button(icon="redo", on_click=lambda: restore_history(history.cursor + 1))
                described(redo.props("flat round dense"), "Rehacer (Ctrl/Command+Y)")
                redo.set_enabled(history.cursor < len(history.actions))
        with ui.element("div").classes("vs-history-list"):
            if not history.actions:
                ui.label("Sin movimientos").classes("text-gray-500 text-sm")
            else:
                ui.button("Estado inicial", icon="history", on_click=lambda: restore_history(0)).props(
                    "flat dense no-caps size=sm").classes("vs-history-entry w-full justify-start" + (" vs-history-current" if history.cursor == 0 else ""))
                for index, action in enumerate(history.actions, 1):
                    described(ui.button(action.label, icon=action.icon, on_click=lambda i=index: restore_history(i)).props(
                        "flat dense no-caps size=sm").classes("vs-history-entry w-full justify-start" +
                        (" vs-history-current" if history.cursor == index else "")), action.label)

    def add_block():
        project = state["project"]
        scene = content.add_content_scene(project)
        state["selected"] = scene.id
        state["selected_ids"] = []
        save("add_block", scene_ids=[scene.id])
        editor.refresh()
        details.refresh()
        details_dialog.open()

    def remove_block(scene):
        with ui.dialog() as dialog, ui.card():
            ui.label("¿Eliminar este bloque y sus elementos de las pistas?")
            def confirm():
                project = state["project"]
                entry = description("delete_block", scene_ids=[scene.id])
                project.scenes.remove(scene)
                project.clips = [c for c in project.clips if c.scene_id != scene.id]
                project.block_links = [pair for pair in project.block_links or [] if scene.id not in pair]
                sync_music_extent(project)
                state["selected"] = project.scenes[0].id if project.scenes else None
                state["selected_ids"] = []
                save(entry)
                dialog.close()
                details_dialog.close()
                editor.refresh()
            with ui.row():
                ui.button("Cancelar", on_click=dialog.close)
                ui.button("Eliminar", on_click=confirm, color="negative")
        dialog.open()

    async def generate_scenes(scenes=None):
        if state["busy"] or not state["project"]:
            return
        project, root = state["project"], state["root"]
        live = {id(scene) for scene in narration.live_narration_scenes(project)}
        if scenes is None:
            scenes = [s for s in narration.live_narration_scenes(project)
                      if narration.narration_status(s, project.narration_defaults, project.pronunciations) != "Lista"]
        scenes = [scene for scene in scenes if id(scene) in live]
        if not scenes:
            notify("No hay narraciones pendientes")
            return
        state["busy"] = True
        failures = []
        begin_operation("Preparando narraciones", measurable=True)
        completed = 0
        try:
            for scene in scenes:
                if (state["project"] is not project or state["closing"] or
                        not any(s is scene for s in narration.live_narration_scenes(project))):
                    completed += 1
                    continue
                advance_operation(completed / len(scenes), f"Narraciones · {completed} de {len(scenes)} bloques terminados")
                state["generating"] = scene.id
                details.refresh()
                tracks.refresh()
                snapshot = deepcopy(scene)
                previous = scene.audio
                applied = False
                try:
                    language, voice, speed = narration.voice_config(snapshot, project.narration_defaults)
                    with tempfile.TemporaryDirectory(prefix="video-progress-") as temp:
                        progress_path = Path(temp) / "progress.txt"
                        def read_progress():
                            try:
                                done, total = map(int, progress_path.read_text().split("/"))
                                if total:
                                    advance_operation((completed + done / total) / len(scenes),
                                                      f"Narraciones · bloque {completed + 1} de {len(scenes)}"
                                                      f" · segmentos {done}/{total}")
                            except (OSError, ValueError):
                                pass
                        timer = ui.timer(0.2, read_progress)
                        try:
                            await background.io_bound(narration.generate, snapshot, root, os.path.expanduser(preferences["tools"]["kokoro_python"]),
                                                      language, voice, speed, progress_path, project.pronunciations,
                                                      **({"ffmpeg": os.path.expanduser(preferences["tools"]["ffmpeg"])} if snapshot.narration_target_frames else {}))
                        finally:
                            timer.deactivate()
                    if (state["project"] is not project or state["closing"] or
                            not any(s is scene for s in narration.live_narration_scenes(project))):
                        continue
                    if (scene.script != snapshot.script or scene.audio != previous
                            or scene.voice_settings != snapshot.voice_settings
                            or scene.subtitle_cues != snapshot.subtitle_cues):
                        failures.append(f"{scene.id} cambió durante la síntesis")
                        continue
                    narration.validate_fragment_narration(scene, project.clips or [],
                                                         snapshot.narration["duration_seconds"])
                    cues = (scene.subtitle_cues if scene.split_fragment else
                            retime_cues(scene.subtitle_cues, source_duration(scene, project.clips or []),
                                        source_duration(snapshot, project.clips or [])))
                    scene.audio, scene.narration = snapshot.audio, snapshot.narration
                    scene.subtitle_cues = cues
                    applied = True
                    if not scene.narration_target_frames and not resize_automatic(project, scene.id, frames(snapshot.narration["duration_seconds"])):
                        failures.append(f"{scene.id} conserva sus tiempos editados")
                    save("narration", scene_ids=[scene.id])
                except (OSError, ValueError, RuntimeError) as exc:
                    failures.append(f"{scene.id} {exc}")
                finally:
                    if not applied and snapshot.audio and snapshot.audio != previous:
                        try:
                            asset_path(root, snapshot.audio).unlink(missing_ok=True)
                        except (OSError, ValueError):
                            pass
                    completed += 1
            finish_operation("\n".join(failures) if failures else "Narraciones guardadas")
            notify("\n".join(failures) if failures else "Narraciones guardadas",
                   type="warning" if failures else "positive", timeout=10000)
        finally:
            if operation["active"]:
                finish_operation("Generación de narraciones interrumpida")
            state["busy"] = False
            state["generating"] = None
            tracks.refresh()
            details.refresh()

    def upload(scene, kind):
        project, root = state["project"], state["root"]
        async def receive(event):
            if state["busy"] or state["project"] is not project:
                notify("Espera a que termine la operación", type="warning")
                return
            state["busy"] = True
            begin_operation("Importando audio" if kind == "audio" else "Importando imagen")
            try:
                content_bytes = await event.file.read()
                snapshot = deepcopy(scene)
                previous = getattr(scene, kind)
                store_asset(root, snapshot, kind, event.file.name, content_bytes)
                if kind == "audio":
                    duration = await background.io_bound(audio_duration, root / snapshot.audio, os.path.expanduser(preferences["tools"]["ffprobe"]))
                    if scene.narration_target_frames and frames(duration) > scene.narration_target_frames:
                        raise ValueError("La narración supera el intervalo reservado. Importa una voz más corta.")
                    snapshot.narration = {"imported": True, "duration_seconds": duration}
                if state["project"] is not project or scene not in project.scenes or getattr(scene, kind) != previous:
                    notify("El bloque cambió durante la importación", type="warning")
                    return
                setattr(scene, kind, getattr(snapshot, kind))
                if kind == "audio":
                    scene.narration = snapshot.narration
                    scene.subtitle_cues = None
                    if not scene.narration_target_frames:
                        resize_automatic(project, scene.id, frames(duration))
                else:
                    scene.pending_image = ""
                save(kind, scene_ids=[scene.id])
                player.refresh()
                tracks.refresh()
                details.refresh()
                finish_operation("Archivo importado")
            except (OSError, ValueError, RuntimeError) as exc:
                finish_operation(str(exc))
                error(exc)
            finally:
                if operation["active"]:
                    finish_operation("Importación interrumpida")
                state["busy"] = False
        return receive

    async def upload_track_image(event):
        project, root = state["project"], state["root"]
        capture = re.fullmatch(r"vscapture-([0-9a-f]{32})-(\d+)\.(png|webm|mp4)", event.file.name)
        if capture:
            if not project or state["busy"] or capture[1] != state["track_token"]:
                notify("El proyecto cambió o la carga no es válida", type="warning")
                return
            state["busy"] = True
            begin_operation("Importando captura")
            try:
                frame, extension = int(capture[2]), capture[3]
                if extension == "png":
                    data = await event.file.read()
                    if state["project"] is not project:
                        return
                    scene, clip = insert_capture_image(project, root, frame, data)
                    operation_name = "capture_image"
                else:
                    with tempfile.TemporaryDirectory() as temp:
                        source = Path(temp) / ("capture." + extension)
                        normalized = Path(temp) / "capture.mp4"
                        await event.file.save(source)
                        if source.stat().st_size > 256 * 1024 * 1024:
                            raise ValueError("La captura supera 256 MiB")
                        await background.io_bound(normalize_capture, source, normalized,
                                                  os.path.expanduser(preferences["tools"]["ffmpeg"]))
                        if state["project"] is not project:
                            return
                        scene, clip = await background.io_bound(insert_video, project, root, normalized, frame,
                            os.path.expanduser(preferences["tools"]["ffprobe"]), capture=True)
                    operation_name = "capture_video"
                state["selected"], state["selected_ids"] = scene.id, [clip.id]
                save(operation_name, scene_ids=[scene.id])
                tracks.refresh()
                player.refresh()
                details.refresh()
                finish_operation("Captura insertada")
            except (OSError, ValueError, RuntimeError) as exc:
                finish_operation(str(exc))
                error(exc)
            finally:
                state["busy"] = False
                if operation["active"]:
                    finish_operation("Importación interrumpida")
            return
        video_match = re.fullmatch(r"vsvideo-([0-9a-f]{32})-(\d+)\.([a-zA-Z0-9]{1,12})", event.file.name)
        if video_match:
            if not project or state["busy"] or video_match[1] != state["track_token"]:
                notify("El proyecto cambió o la carga no es válida", type="warning")
                return
            state["busy"] = True
            begin_operation("Importando vídeo")
            try:
                with tempfile.TemporaryDirectory() as temp:
                    source = Path(temp) / ("video." + video_match[3])
                    await event.file.save(source)
                    if state["project"] is not project:
                        return
                    scene, clip = await background.io_bound(insert_video, project, root, source,
                                                            int(video_match[2]), os.path.expanduser(preferences["tools"]["ffprobe"]))
                state["selected"], state["selected_ids"] = scene.id, [clip.id]
                save("add_video", scene_ids=[scene.id])
                tracks.refresh()
                player.refresh()
                details.refresh()
                finish_operation("Vídeo importado")
            except (OSError, ValueError, RuntimeError) as exc:
                finish_operation(str(exc))
                error(exc)
            finally:
                state["busy"] = False
                if operation["active"]:
                    finish_operation("Importación interrumpida")
            return
        match = re.fullmatch(r"vsdrop-([0-9a-f]{32})-(\d+)\.(png|jpe?g|webp)", event.file.name, re.IGNORECASE)
        if not project or state["busy"] or not match or match[1] != state["track_token"]:
            notify("El proyecto cambió o la carga no es válida", type="warning")
            return
        token, frame, extension = match.groups()
        state["busy"] = True
        begin_operation("Importando imagen")
        try:
            data = await event.file.read()
            if state["project"] is not project or state["track_token"] != token:
                return
            scene, clip = add_curtain(project, root, int(frame), "image." + extension.lower(), data)
            state["selected"], state["selected_ids"] = scene.id, [clip.id]
            save("add_image", scene_ids=[scene.id])
            tracks.refresh()
            player.refresh()
            details.refresh()
            finish_operation("Imagen importada")
        except (OSError, ValueError, RuntimeError) as exc:
            finish_operation(str(exc))
            error(exc)
        finally:
            if operation["active"]:
                finish_operation("Importación interrumpida")
            state["busy"] = False

    track_upload = ui.upload(on_upload=upload_track_image, auto_upload=True, multiple=True
                             ).classes("vs-track-upload").style("display:none")

    async def make_video(resolution="720p"):
        if not state["project"]:
            return
        if state["busy"]:
            notify("Espera a que termine la operación en curso", type="warning")
            return
        project, root = deepcopy(state["project"]), state["root"]
        target = None
        cancellation = RenderCancellation()
        state["busy"] = True
        begin_operation("Exportando vídeo", measurable=True,
                        cancellation=cancellation)
        updates = SimpleQueue()
        def drain():
            latest = None
            while True:
                try:
                    latest = updates.get_nowait()
                except Empty:
                    break
            if latest:
                value, message = latest
                advance_operation(value, f"{message} · {value:.0%}")
        timer = ui.timer(0.2, drain)
        try:
            target = reserve_export(Path(preferences["paths"]["exports"]).expanduser(), project.title)
            await background.io_bound(render_timeline, project, root, target, os.path.expanduser(preferences["tools"]["ffmpeg"]), os.path.expanduser(preferences["tools"]["ffprobe"]),
                                      resolution, False, lambda value, message: updates.put((value, message)),
                                      cancellation)
            drain()
            finish_operation(f"Vídeo guardado en {target}")
            notify(f"Vídeo guardado en {target}", type="positive", timeout=10000)
            with client:
                ui.download(str(target))
        except RenderCancelled:
            if target:
                target.unlink(missing_ok=True)
            finish_operation("Exportación cancelada")
        except (OSError, ValueError, RuntimeError) as exc:
            if cancellation.published:
                finish_operation(f"Vídeo guardado en {target}")
                notify(f"No se pudo presentar el resultado: {exc}", type="warning")
            else:
                if target:
                    target.unlink(missing_ok=True)
                if cancellation.cancelled:
                    finish_operation("Exportación cancelada")
                else:
                    finish_operation(f"No se pudo completar el vídeo: {exc}")
                    error(exc)
        finally:
            timer.deactivate()
            if operation["active"]:
                finish_operation("Generación de vídeo interrumpida")
            state["busy"] = False

    async def check_project():
        if state["busy"] or not state["project"]:
            return
        project, root = deepcopy(state["project"]), state["root"]
        state["busy"] = True
        begin_operation("Validando entradas")
        try:
            errors = await background.io_bound(validate_media, project, root, os.path.expanduser(preferences["tools"]["ffprobe"]))
            finish_operation("\n".join(errors) if errors else "Entradas válidas")
            notify("\n".join(errors) if errors else "Entradas válidas",
                      type="negative" if errors else "positive", timeout=10000)
        except (OSError, ValueError, RuntimeError) as exc:
            finish_operation(str(exc))
            error(exc)
        finally:
            if operation["active"]:
                finish_operation("Validación interrumpida")
            state["busy"] = False

    @ui.refreshable
    def player():
        project = state["project"]
        if not project:
            with ui.element("div").classes("vs-preview vs-player-empty"):
                ui.label("Vista previa").classes("text-gray-400")
            return
        plan = playback_plan(project, state["root"], preview_route, state["track_token"], fingerprint(project))
        encoded = escape(json.dumps(plan, ensure_ascii=True), quote=True)
        def transport_button(action, operation):
            spec = RENDER_OPERATIONS[operation]
            label = escape(spec.template, quote=True)
            extra = ""
            if action == "play":
                stop = RENDER_OPERATIONS["preview_stop"]
                extra = f' data-play-label="{label}" data-stop-label="{escape(stop.template, quote=True)}" data-stop-icon="{stop.icon}"'
            return (f'<button type="button" class="vs-transport-button" data-live-action="{action}" '
                    f'aria-label="{label}" title="{label}"{extra}><span class="material-icons" '
                    f'aria-hidden="true">{spec.icon}</span></button>')
        controls = "".join(transport_button(action, operation) for action, operation in (
            ("start", "preview_start"), ("play", "preview"), ("end", "preview_end")))
        volume = RENDER_OPERATIONS["preview_volume"]
        volume_control = (
            '<div class="vs-master-volume" title="Volumen de vista previa">'
            f'<button type="button" class="vs-volume-mute" data-live-mute aria-label="{volume.template}" '
            f'title="Silenciar vista previa"><span class="material-icons" aria-hidden="true">{volume.icon}</span></button>'
            f'<div class="vs-volume-slider"><input type="range" min="0" max="100" step="1" value="100" '
            f'data-live-volume aria-label="{volume.template}" title="{volume.template}">'
            '<div class="vs-volume-meter" data-live-meter role="meter" aria-label="Nivel de la mezcla" '
            'aria-valuemin="0" aria-valuemax="100" aria-valuenow="0"><span></span></div>'
            '<span class="vs-volume-value" data-live-volume-value aria-hidden="true">100 %</span></div></div>')
        ui.html(
            f'<div data-live-plan="{encoded}">'
            '<div class="vs-preview vs-live-stage" data-live-stage>'
            '<div class="vs-live-subtitle" data-live-subtitle data-vs-user></div>'
            '<div class="vs-live-message" data-live-message role="status"></div>'
            f'</div><div class="vs-transport" role="group" aria-label="Controles de reproducción">{controls}{volume_control}</div></div>',
            sanitize=False).classes("vs-player-content")

    @ui.refreshable
    def tracks():
        if state["project"]:
            ui.html(timeline_html(state["project"], state["selected"], state["scale"], state["generating"],
                                  state["selected_ids"], state["root"], os.path.expanduser(preferences["tools"]["ffmpeg"]), image_url=image_route,
                                  upload_token=state["track_token"],
                                  upload_url=f"/_nicegui/client/{client.id}/upload/{track_upload.id}"),
                    sanitize=False).classes("w-full")

    @ui.refreshable
    def details():
        scene = selected_scene()
        if not scene:
            ui.label("Selecciona un bloque.")
            return
        project = state["project"]
        index = project.scenes.index(scene) + 1
        with ui.card().classes("w-full"):
            is_video = any(c.scene_id == scene.id and c.kind == "video" for c in project.clips or [])
            if scene.video and is_video and scene.visual_only:
                ui.label("Clip de vídeo").classes("text-xl font-bold")
                ui.label("Con audio original" if scene.video_has_audio else "Sin audio original")
                if scene.script:
                    ui.label(scene.script).props("data-vs-user")
                ui.button("Eliminar bloque", on_click=lambda: remove_block(scene)).props("flat color=negative")
                return
            if scene.visual_only:
                label = {"opening": "Cortinilla de apertura", "closing": "Cortinilla de cierre"}.get(scene.role, "Imagen del montaje")
                ui.label(label).classes("text-xl font-bold")
                if scene.image_prompt:
                    ui.label(scene.image_prompt).classes("text-gray-500").props("data-vs-user")
                ui.upload(label="Reemplazar imagen", on_upload=upload(scene, "image"),
                          auto_upload=True, max_file_size=MAX_IMAGE).props("accept=.png,.jpg,.jpeg,.webp")
                ui.button("Eliminar cortinilla", on_click=lambda: remove_block(scene)).props("flat color=negative")
                return
            ui.label(f"Detalles del bloque {index}").classes("text-xl font-bold")
            status_label = ui.label("Generando" if state["generating"] == scene.id else
                                    narration.narration_status(scene, project.narration_defaults, project.pronunciations)).classes("font-medium")
            def script_changed(event):
                scene.script = event.value
                scene.subtitle_cues = None
                status_label.text = narration.narration_status(scene, project.narration_defaults, project.pronunciations)
                save("script", scene_ids=[scene.id])
                tracks.refresh()
                if not scene.voice_settings.get("language"):
                    lang, selected_voice, rate = narration.voice_config(scene, project.narration_defaults)
                    language.value = lang
                    voice.options = list(narration.VOICES[lang])
                    voice.value = selected_voice
                    speed.value = rate
            ui.textarea("Guion", value=scene.script, on_change=script_changed).classes("w-full")
            if is_video:
                ui.label("Vídeo del original con narración")
            else:
                if not scene.image:
                    ui.label("Imagen pendiente").classes("text-amber-700")
                with ui.expansion("Imagen y archivos").classes("w-full"):
                    ui.label(scene.image_prompt or f"Imagen horizontal 16:9 sin texto para {scene.script}").props("data-vs-user")
                    ui.upload(label="Importar imagen", on_upload=upload(scene, "image"),
                              auto_upload=True).props("accept=.png,.jpg,.jpeg,.webp")
            ui.upload(label="Importar audio", on_upload=upload(scene, "audio"),
                      auto_upload=True).props("accept=.wav,.mp3,.m4a,.flac,.ogg")
            lang, selected_voice, rate = narration.voice_config(scene, project.narration_defaults)
            with ui.row().classes("w-full items-center"):
                language = ui.select(list(narration.VOICES), value=lang, label="Idioma")
                voice = ui.select(list(narration.VOICES[lang]), value=selected_voice, label="Voz")
                speed = ui.number("Velocidad", value=rate, min=0.5, max=2, step=0.1)
            def language_changed(event):
                if not scene.voice_settings.get("language") and event.value == narration.voice_config(scene, project.narration_defaults)[0]:
                    return
                language_value = event.value
                voice.options = list(narration.VOICES[language_value])
                voice.value = voice.options[0]
                speed.value = narration.DEFAULT_SPEED[language_value]
                scene.voice_settings = {"language": language_value, "voice": voice.value, "speed": speed.value}
                save("scene_voice", scene_ids=[scene.id])
                status_label.text = narration.narration_status(scene, project.narration_defaults, project.pronunciations)
            def settings_changed(event):
                if speed.value is not None and 0.5 <= speed.value <= 2:
                    if not scene.voice_settings.get("language") and (language.value, voice.value, speed.value) == narration.voice_config(scene, project.narration_defaults):
                        return
                    scene.voice_settings = {"language": language.value, "voice": voice.value, "speed": speed.value}
                    save("scene_voice", scene_ids=[scene.id])
                    status_label.text = narration.narration_status(scene, project.narration_defaults, project.pronunciations)
            language.on_value_change(language_changed)
            voice.on_value_change(settings_changed)
            speed.on_value_change(settings_changed)
            def automatic_voice():
                scene.voice_settings = {"inherit": True}
                save("scene_voice", scene_ids=[scene.id])
                details.refresh()
            ui.button("Usar voz del proyecto", on_click=automatic_voice).props("flat")
            with ui.row():
                ui.button("Regenerar narración" if scene.audio else "Generar narración",
                          on_click=lambda: generate_scenes([scene]))
                ui.button("Eliminar bloque", on_click=lambda: remove_block(scene)).props("flat color=negative")
            duration = scene.narration.get("duration_seconds")
            if duration and any(c.scene_id == scene.id and c.kind == "audio" and
                                (c.offset or c.end - c.start < frames(duration))
                                for c in project.clips or []):
                ui.label("El recorte puede cortar parte de la narración.").classes("text-amber-700")

    def set_zoom(scale):
        state["scale"] = scale
        if state["project"]:
            save_working()
        editor.refresh()

    def export_dialog():
        if not state["project"]:
            notify("Abre un proyecto antes de exportar", type="warning")
            return
        with ui.dialog() as dialog, ui.card().classes("w-full max-w-md"):
            ui.label("Exportar vídeo").classes("text-xl font-bold")
            resolution = ui.select(list(RESOLUTIONS), value=state["resolution"], label="Resolución final")
            async def export():
                if state["busy"]:
                    notify("Espera a que termine la operación en curso", type="warning")
                    return
                state["resolution"] = resolution.value
                save_working()
                dialog.close()
                await make_video(resolution.value)
            with ui.row():
                ui.button("Validar entradas", on_click=check_project).props("outline")
                ui.button("Exportar vídeo", on_click=export)
                ui.button("Cancelar", on_click=dialog.close).props("flat")
        dialog.open()

    def music_dialog():
        project = state["project"]
        if not project or state["busy"]:
            return
        with ui.dialog() as dialog, ui.card().classes("w-full max-w-lg"):
            ui.label("Música de fondo").classes("text-xl font-bold")
            ui.label("1. Abre una pista recomendada en Pixabay y descárgala a tu equipo.")
            with ui.scroll_area().classes("w-full h-40"):
                for key, item in music.CATALOG.items():
                    ui.link(item["title"], music.track_page(key), new_tab=True)
            ui.button("Abrir búsqueda en Pixabay", icon="open_in_new",
                      on_click=lambda: ui.navigate.to(music.CONFIG["search_url"], new_tab=True)).props("outline")
            ui.label("2. Arrastra el archivo descargado aquí o selecciónalo desde tu equipo.")
            ui.label("La música actual se conserva si el archivo no es válido.").classes("text-sm text-gray-500")
            ui.label("Actual: " + project.music.get("title", "Sin música")).classes("font-medium")

            async def import_music(event):
                if state["busy"] or state["project"] is not project:
                    return
                state["busy"] = True
                begin_operation("Importando música")
                try:
                    data = await event.file.read()
                    metadata = await background.io_bound(music.store_audio, state["root"], event.file.name,
                                                         data, os.path.expanduser(preferences["tools"]["ffprobe"]))
                    if state["project"] is not project:
                        return
                    music.set_music(project, metadata)
                    save("music")
                    tracks.refresh()
                    dialog.close()
                    finish_operation("Música guardada en el proyecto")
                    notify("Música guardada en el proyecto", type="positive")
                except (OSError, ValueError, RuntimeError) as exc:
                    finish_operation(str(exc))
                    error(exc)
                finally:
                    if operation["active"]:
                        finish_operation("Importación interrumpida")
                    state["busy"] = False

            ui.upload(label="Arrastra o selecciona un audio", on_upload=import_music, auto_upload=True,
                      max_file_size=music.MAX_AUDIO,
                      on_rejected=lambda: notify("El audio supera 100 MiB", type="negative")).props(
                          "accept=.mp3,.wav,.m4a,.flac,.ogg")
            ui.button("Cerrar", on_click=dialog.close).props("flat")
        dialog.open()

    def volume_dialog(attribute, title):
        project = state["project"]
        if not project or state["busy"]:
            return
        with ui.dialog() as dialog, ui.card().classes("w-full max-w-sm"):
            ui.label(title).classes("text-xl font-bold")
            value = ui.slider(min=0, max=100, step=1,
                              value=round(getattr(project, attribute) * 100)).classes("w-full")
            label = ui.label(f"{value.value:.0f}%")
            value.on_value_change(lambda event: label.set_text(f"{event.value:.0f}%"))
            def apply_volume():
                if state["project"] is project and not state["busy"]:
                    if set_track_volume(project, attribute, int(value.value)):
                        save(attribute)
                dialog.close()
            with ui.row():
                ui.button("Guardar", on_click=apply_volume)
                ui.button("Cancelar", on_click=dialog.close).props("flat")
        dialog.open()

    def volumes_dialog():
        project = state["project"]
        if not project or state["busy"]:
            return
        with ui.dialog() as dialog, ui.card().classes("w-full max-w-sm"):
            ui.label("Volúmenes del proyecto").classes("text-xl font-bold")
            levels = {}
            for attribute, title in (("voice_volume", "Volumen de voz"),
                                     ("music_volume", "Volumen de música"),
                                     ("video_volume", "Volumen de audio de vídeo")):
                ui.label(title)
                slider = ui.slider(min=0, max=100, step=1,
                                   value=round(getattr(project, attribute) * 100)).classes("w-full").props(
                                       f'aria-label="{title}"')
                label = ui.label(f"{slider.value:.0f}%")
                slider.on_value_change(lambda event, text=label: text.set_text(f"{event.value:.0f}%"))
                levels[attribute] = slider

            def apply_volumes():
                if state["project"] is not project or state["busy"]:
                    return
                values = {key: int(slider.value) for key, slider in levels.items()
                          if int(slider.value) != round(getattr(project, key) * 100)}
                if any(not 0 <= value <= 100 for value in values.values()):
                    error("Volumen inválido")
                    return
                changed = False
                for key, value in values.items():
                    changed |= set_track_volume(project, key, value)
                if changed:
                    save("volumes")
                dialog.close()

            with ui.row():
                ui.button("Guardar", on_click=apply_volumes)
                ui.button("Cancelar", on_click=dialog.close).props("flat")
        dialog.open()

    def fade_dialog():
        project = state["project"]
        if not project or state["busy"]:
            return
        with ui.dialog() as dialog, ui.card().classes("w-full max-w-sm"):
            ui.label("Fundidos del vídeo").classes("text-xl font-bold")
            start = ui.color_input("Color de inicio", value=picker_color(project.start_color), preview=True)
            end = ui.color_input("Color de final", value=picker_color(project.end_color), preview=True)
            def apply_colors():
                if state["project"] is project and not state["busy"]:
                    try:
                        colors = stored_color(start.value), stored_color(end.value)
                    except ValueError as exc:
                        error(exc)
                        return
                    if (project.start_color, project.end_color) != colors:
                        project.start_color, project.end_color = colors
                        save("video_colors")
                dialog.close()
            with ui.row():
                ui.button("Guardar", on_click=apply_colors)
                ui.button("Cancelar", on_click=dialog.close).props("flat")
        dialog.open()

    def subtitles_dialog():
        project = state["project"]
        if not project or state["busy"]:
            return
        scenes = {scene.id: scene for scene in project.scenes if scene.audio and not scene.visual_only}
        drafts = {}
        selected = state["selected"] if state["selected"] in scenes else next(iter(scenes), None)
        sample_index = 0
        style_values = {"size": project.subtitle_size}

        def draft(scene_id):
            if scene_id not in drafts:
                drafts[scene_id] = [asdict(cue) for cue in scene_cues(scenes[scene_id], project.clips or [])]
            return drafts[scene_id]

        @ui.refreshable
        def sample():
            scene = scenes.get(selected)
            items = draft(selected) if scene else []
            cue = items[min(sample_index, len(items) - 1)] if items else None
            image_scene = None
            if scene and cue:
                voice = next((clip for clip in project.clips or [] if clip.kind == "audio"
                              and clip.scene_id == selected and clip.offset < cue["end"]
                              and cue["start"] < clip.offset + clip.end - clip.start), None)
                if voice:
                    frame = voice.start + voice.subtitle_shift + max(0, cue["start"] - voice.offset)
                    image_clip = next((clip for clip in project.clips or [] if clip.kind == "image"
                                       and clip.start <= frame < clip.end), None)
                    if image_clip:
                        image_scene = next((s for s in project.scenes if s.id == image_clip.scene_id), None)
            if not cue:
                image_scene = next((s for s in project.scenes if s.id == state["selected"] and s.image), None)
                if image_scene is None:
                    image_scene = next((s for s in project.scenes if s.image), None)
            with ui.element("div").classes("relative w-full overflow-hidden bg-black").style(
                    "aspect-ratio:16/9; flex:0 0 auto"):
                if image_scene and image_scene.image:
                    ui.image(asset_path(state["root"], image_scene.image)).classes("absolute inset-0 w-full h-full").props("fit=contain")
                text = cue["text"] if cue and cue["text"].strip() else "Ejemplo de subtítulo"
                try:
                    with tempfile.TemporaryDirectory() as temp:
                        path = Path(temp) / "sample.png"
                        render_subtitle(text, 640, 360, style_values["size"], path,
                                        color.value, opacity.value / 100)
                        data = base64.b64encode(path.read_bytes()).decode()
                    ui.image("data:image/png;base64," + data).classes("absolute inset-0 w-full h-full").props("fit=fill")
                except (ValueError, RuntimeError, OSError) as exc:
                    ui.label(str(exc)).classes("absolute bottom-0 text-red-400")

        @ui.refreshable
        def rows():
            if selected is None:
                ui.label("No hay narraciones disponibles.")
                return
            duration = source_duration(scenes[selected], project.clips or [])
            ui.label(f"Tiempos del audio original · {duration / FPS:.2f} s").classes("text-sm")
            for index, cue in enumerate(draft(selected)):
                def set_time(event, item=cue, key="start"):
                    item[key] = round(event.value * FPS) if event.value is not None else -1

                with ui.row().classes("w-full items-center gap-2"):
                    ui.number("Inicio (s)", value=round(cue["start"] / FPS, 3), min=0, step=.1,
                              on_change=set_time).classes("w-28")
                    ui.number("Fin (s)", value=round(cue["end"] / FPS, 3), min=0, step=.1,
                              on_change=lambda event, item=cue: set_time(event, item, "end")).classes("w-28")
                    ui.input("Texto", value=cue["text"],
                             on_change=lambda event, item=cue: item.update(text=event.value)).classes("flex-1")

                    def show(i=index):
                        nonlocal sample_index
                        sample_index = i
                        sample.refresh()

                    def remove(i=index):
                        draft(selected).pop(i)
                        rows.refresh()
                        sample.refresh()

                    ui.button(icon="visibility", on_click=show).props('flat round dense aria-label="Mostrar en la muestra"').tooltip("Mostrar en la muestra")
                    ui.button(icon="delete", on_click=remove).props('flat round dense aria-label="Eliminar frase"').tooltip("Eliminar frase")

            def add():
                items = draft(selected)
                start = items[-1]["end"] if items else 0
                if start >= duration:
                    notify("Deja espacio al final del audio para añadir una frase", type="warning")
                    return
                items.append({"start": start, "end": min(duration, start + FPS * 3), "text": ""})
                rows.refresh()

            def reset():
                drafts[selected] = [asdict(cue) for cue in estimate_cues(scenes[selected].script, duration)]
                rows.refresh()
                sample.refresh()

            with ui.row():
                ui.button("Añadir frase", on_click=add).props("outline")
                ui.button("Estimar desde el guion", on_click=reset).props("flat")

        def change_scene(event):
            nonlocal selected, sample_index
            selected = event.value
            sample_index = 0
            rows.refresh()
            sample.refresh()

        def apply():
            if state["busy"] or state["project"] is not project:
                return
            try:
                for scene_id, items in drafts.items():
                    validate_cues([Cue(**item) for item in items], source_duration(scenes[scene_id], project.clips or []))
                for scene_id, items in drafts.items():
                    scenes[scene_id].subtitle_cues = deepcopy(items)
                project.subtitle_size = style_values["size"]
                project.subtitle_color = color.value
                project.subtitle_opacity = opacity.value / 100
                save("subtitles")
                tracks.refresh()
                player.refresh()
                dialog.close()
            except (ValueError, TypeError) as exc:
                error(exc)

        with ui.dialog() as dialog, ui.card().classes("w-full max-w-3xl max-h-[90vh] overflow-y-auto"):
            ui.label("Subtítulos de voz").classes("text-xl font-bold")
            def change_size(delta):
                style_values["size"] = max(2, min(8, style_values["size"] + delta))
                size_label.text = f'{style_values["size"]:g}%'
                sample.refresh()

            with ui.row().classes("items-center"):
                ui.label("Tamaño de letra")
                ui.button(icon="remove", on_click=lambda: change_size(-.5)).props(
                    'round flat aria-label="Reducir letra"').tooltip("Reducir letra")
                size_label = ui.label(f'{style_values["size"]:g}%')
                ui.button(icon="add", on_click=lambda: change_size(.5)).props(
                    'round flat aria-label="Ampliar letra"').tooltip("Ampliar letra")
            color = ui.toggle({"white": "Blanco", "black": "Negro"}, value=project.subtitle_color,
                              on_change=lambda: sample.refresh()).props('aria-label="Color de letra"')
            ui.label("Opacidad del fondo")
            opacity_label = ui.label(f"{project.subtitle_opacity * 100:.0f}%")

            def change_opacity():
                opacity_label.text = f"{opacity.value:.0f}%"
                sample.refresh()

            opacity = ui.slider(min=0, max=100, step=1, value=round(project.subtitle_opacity * 100),
                                on_change=change_opacity)
            if scenes:
                numbers = {scene.id: index for index, scene in enumerate(project.scenes, 1)}
                ui.select({key: f"Bloque {numbers[key]}" for key in scenes}, value=selected,
                          label="Narración", on_change=change_scene).classes("w-full")
            ui.label("Muestra sobre la imagen del bloque").classes("font-medium")
            sample()
            rows()
            with ui.row():
                ui.button("Guardar subtítulos", on_click=apply)
                ui.button("Cancelar", on_click=dialog.close).props("flat")
        dialog.open()

    def track_action(event):
        action = event.args.get("action")
        if action == "video_audio_toggle":
            project = state["project"]
            if project and not state["busy"]:
                project.video_enabled = not project.video_enabled
                save("video_audio_toggle")
                tracks.refresh()
                player.refresh()
        elif action == "video_audio_volume":
            volume_dialog("video_volume", "Volumen de audio de vídeo")
        elif action == "voice_volume":
            volume_dialog("voice_volume", "Volumen de voz")
        elif action == "music_volume":
            volume_dialog("music_volume", "Volumen de música")
        elif action == "music":
            music_dialog()
        elif action == "subtitles":
            subtitles_dialog()
        elif action in ("subtitles_toggle", "music_toggle"):
            project = state["project"]
            if project and not state["busy"]:
                if action == "subtitles_toggle":
                    project.subtitles_enabled = not project.subtitles_enabled
                    save("subtitles_toggle")
                else:
                    project.music_enabled = not project.music_enabled
                    save("music_toggle")
                tracks.refresh()
                player.refresh()

    ui.on("vs_track_action", track_action)

    def pronunciation_dialog():
        project = state["project"]
        if not project or state["busy"]:
            notify("Abre un proyecto y espera a que termine la operación", type="warning")
            return
        draft = [{"term": term, "reading": reading} for term, reading in project.pronunciations.items()]

        async def listen(text):
            if state["busy"] or state["project"] is not project:
                return
            if not text or not text.strip():
                notify("Escribe una lectura o una frase de prueba", type="warning")
                return
            state["busy"] = True
            begin_operation("Generando prueba de pronunciación")
            try:
                audio = await background.io_bound(narration.preview_pronunciation, text.strip(),
                                                  os.path.expanduser(preferences["tools"]["kokoro_python"]), project.narration_defaults)
                player_slot.clear()
                with player_slot:
                    source = "data:audio/wav;base64," + base64.b64encode(audio).decode()
                    ui.audio(source, autoplay=True).classes("w-full")
                finish_operation("Prueba de pronunciación preparada")
            except (OSError, ValueError, RuntimeError) as exc:
                finish_operation(str(exc))
                error(exc)
            finally:
                if operation["active"]:
                    finish_operation("Prueba interrumpida")
                state["busy"] = False

        def listen_phrase():
            try:
                return listen(spoken_text(phrase.value or "", from_rows(draft)))
            except ValueError as exc:
                error(exc)

        @ui.refreshable
        def entries():
            if not draft:
                ui.label("Todavía no hay términos configurados.").classes("text-gray-500")
            for index, item in enumerate(draft):
                with ui.row().classes("w-full items-center gap-2"):
                    ui.input("Término original", value=item["term"],
                             on_change=lambda e, row=item: row.update(term=e.value)).classes("flex-1")
                    ui.input("Texto para pronunciar", value=item["reading"],
                             on_change=lambda e, row=item: row.update(reading=e.value)).classes("flex-1")
                    ui.button(icon="volume_up", on_click=lambda row=item: listen(row["reading"])).props(
                        'flat round aria-label="Escuchar lectura"').tooltip("Escuchar lectura")
                    def remove(i=index):
                        draft.pop(i)
                        entries.refresh()
                    ui.button(icon="delete", on_click=remove).props(
                        'flat round aria-label="Eliminar término"').tooltip("Eliminar término")

        def add():
            draft.append({"term": "", "reading": ""})
            entries.refresh()

        def apply():
            if state["busy"] or state["project"] is not project:
                return
            try:
                updated = from_rows(draft)
            except ValueError as exc:
                error(exc)
                return
            project.pronunciations = updated
            save("pronunciations")
            tracks.refresh()
            details.refresh()
            dialog.close()
            notify("Diccionario guardado. Regenera las narraciones desactualizadas cuando quieras.",
                   type="positive")

        with ui.dialog() as dialog, ui.card().classes("w-full max-w-3xl max-h-[90dvh] overflow-y-auto"):
            ui.label("Pronunciación del proyecto").classes("text-xl font-bold")
            ui.label("Añade solo las excepciones. El guion y los subtítulos conservan el texto original. "
                     "Las coincidencias respetan mayúsculas y límites de palabra.")
            entries()
            ui.button("Añadir término", icon="add", on_click=add).props("outline")
            ui.separator()
            phrase = ui.input("Frase de prueba").classes("w-full")
            ui.button("Escuchar frase con sustituciones", icon="volume_up", on_click=listen_phrase).props("flat")
            player_slot = ui.column().classes("w-full")
            with ui.row():
                ui.button("Guardar diccionario", on_click=apply)
                ui.button("Cancelar", on_click=dialog.close).props("flat")
        dialog.open()

    def voice_dialog():
        project = state["project"]
        if not project or state["busy"]:
            notify("Abre un proyecto y espera a que termine la operación", type="warning")
            return
        defaults = project.narration_defaults
        with ui.dialog() as dialog, ui.card().classes("w-full max-w-md max-h-[90dvh] overflow-y-auto"):
            ui.label("Voz del proyecto").classes("text-xl font-bold")
            language = ui.select(["Automático", *narration.VOICES],
                                 value=defaults.get("language") if defaults.get("language") in narration.VOICES
                                 else "Automático", label="Idioma")
            selected = language.value if language.value in narration.VOICES else "es"
            voice = ui.select(list(narration.VOICES[selected]), value=defaults.get("voice", narration.VOICES[selected][0]), label="Voz")
            speed = ui.number("Velocidad", value=defaults.get("speed", narration.DEFAULT_SPEED[selected]), min=0.5, max=2, step=0.1)
            automatic = AutomaticVoices()
            automatic.load(defaults)
            voice_draft = FixedVoiceDraft(automatic, voice, speed,
                                          language.value if language.value in narration.VOICES else "auto")
            fixed_visible = language.value != "Automático"
            voice.set_visibility(fixed_visible)
            speed.set_visibility(fixed_visible)
            automatic.container.set_visibility(not fixed_visible)
            def update_voice(event):
                voice_draft.change(event.value if event.value in narration.VOICES else "auto")
                voice.set_enabled(event.value != "Automático")
                speed.set_enabled(event.value != "Automático")
                voice.set_visibility(event.value != "Automático")
                speed.set_visibility(event.value != "Automático")
                automatic.container.set_visibility(event.value == "Automático")
            language.on_value_change(update_voice)
            voice.set_enabled(language.value != "Automático")
            speed.set_enabled(language.value != "Automático")
            async def apply_voice():
                if state["project"] is not project or state["busy"] or state["closing"]:
                    return
                if language.value != "Automático" and (speed.value is None or not 0.5 <= speed.value <= 2):
                    error("Velocidad inválida")
                    return
                updated = narration.make_voice_defaults(
                    "auto" if language.value == "Automático" else language.value,
                    voice.value, speed.value, automatic.read())
                if not narration.valid_voice_defaults(updated):
                    error("Voz predeterminada inválida")
                    return
                if narration.voice_preferences(updated) == narration.voice_preferences(project.narration_defaults):
                    dialog.close()
                    return
                project.narration_defaults = updated
                save("project_voice")
                dialog.close()
                tracks.refresh()
                await generate_scenes(narration.project_voice_scenes(project))
            with ui.row():
                ui.button("Guardar selección", on_click=apply_voice)
                ui.button("Cancelar", on_click=dialog.close).props("flat")
        dialog.open()

    @ui.refreshable
    def editor():
        project = state["project"]

        def mark_boundary(side):
            try:
                set_boundary(project, side, project.playhead_frame)
                save("video_" + side)
                tracks.refresh()
            except ValueError as exc:
                error(exc)

        def restore_automatic():
            set_automatic(project)
            save("video_auto")
            tracks.refresh()

        def panel_button(key, title, action, enabled=True):
            spec = PANEL_OPERATIONS[key]
            button = ui.button(title, icon=spec.icon, on_click=action, color=None).classes("vs-panel-card")
            button.props(f'aria-label="{escape(title, quote=True)}" data-tip="{escape(spec.template, quote=True)}"')
            button.set_enabled(enabled)
            return button

        with ui.element("div").classes("vs-top"):
            with ui.element("div").classes("vs-section vs-project-panel vs-create-panel"):
                ui.label("Nuevo proyecto").classes("vs-section-title")
                with ui.element("div").classes("vs-create-actions"):
                    panel_button("create_ai", "Vídeo con IA", lambda: choose_project(open_session_hub))
                    panel_button("create_images", "Imágenes y guion", lambda: choose_project(open_default_guided))
                    panel_button("create_manual", "Edición manual",
                                 lambda: choose_project(lambda: ui.timer(0.01, create_video_project, once=True)))
                    panel_button("open", "Abrir proyecto", lambda: choose_project(open_dialog.open))
            with ui.element("div").classes("vs-section vs-project-panel vs-active-panel" + ("" if project else " vs-inactive")):
                ui.label("Proyecto").classes("vs-section-title")
                def title_changed(event):
                    if project:
                        project.title = event.value
                        save("title")
                ui.input("Título del vídeo", value=project.title if project else "", on_change=title_changed).classes("w-full").set_enabled(bool(project))
                with ui.element("div").classes("vs-active-actions"):
                    panel_button("save", "Guardar", save_project_dialog, bool(project))
                    panel_button("music", "Música", music_dialog, bool(project))
                    panel_button("volumes", "Volúmenes", volumes_dialog, bool(project))
                    panel_button("voice", "Voz", voice_dialog, bool(project))
                    panel_button("pronunciation", "Pronunciación", pronunciation_dialog, bool(project))
                    panel_button("fades", "Fundidos", fade_dialog, bool(project))
                    panel_button("subtitles", "Subtítulos", subtitles_dialog, bool(project))
            with ui.element("div").classes("vs-section vs-player-panel" + ("" if project else " vs-inactive")):
                ui.label("Vista previa").classes("vs-section-title")
                player()
                with ui.element("div").classes("vs-output-actions"):
                    described(ui.button("Exportar", icon="file_download", on_click=export_dialog),
                              "Exportar vídeo").set_enabled(bool(project))
        inactive = "" if project else " vs-inactive"
        inactive_props = 'inert aria-disabled="true"' if not project else ""
        with ui.element("div").classes("vs-toolbar" + inactive).props('role="toolbar" aria-label="Montaje" ' + inactive_props):
            ui.label("Montaje").classes("text-xl font-bold")
            capture_control = APPLICATION_OPERATIONS["screen_capture"]
            described(ui.button(icon=capture_control.icon).props("flat round dense data-vs-screen-capture"),
                      capture_control.template).set_enabled(bool(project))
            described(ui.button(icon="zoom_out", on_click=lambda: set_zoom(zoom_scale(state["scale"], "out"))).props("flat round dense"),
                      "Reducir zoom").set_enabled(bool(project))
            described(ui.button(icon="zoom_in", on_click=lambda: set_zoom(zoom_scale(state["scale"], "in"))).props("flat round dense"),
                      "Ampliar zoom").set_enabled(bool(project))
            described(ui.button(icon="content_cut", on_click=lambda: split_event(type("Event", (), {"args": {}})())).props("flat round dense"),
                      "Dividir selección en el cursor (S)").set_enabled(bool(project))
            described(ui.button(icon="blur_on", on_click=lambda: toggle_dissolve()).props("flat round dense"),
                      "Disolución · activar o desactivar en la frontera").set_enabled(bool(project))
            described(ui.button(icon="add", on_click=add_block).props("flat round dense"),
                      "Añadir bloque").set_enabled(bool(project))
            described(ui.button(icon="refresh", on_click=lambda: generate_scenes()).props("flat round dense"),
                      "Reintentar narraciones pendientes").set_enabled(bool(project))
        with ui.element("div").classes("vs-timeline-area" + inactive).props(inactive_props):
            with ui.element("div").classes("vs-track-panel"):
                with ui.element("div").classes("vs-range-tools").props('role="toolbar" aria-label="Intervalo del vídeo"'):
                    described(ui.button(icon="first_page", on_click=lambda: mark_boundary("start")).props("flat round dense color=grey"),
                              "Marcar inicio en el cursor").set_enabled(bool(project))
                    described(ui.button(icon="last_page", on_click=lambda: mark_boundary("end")).props("flat round dense color=grey"),
                              "Marcar fin en el cursor").set_enabled(bool(project))
                    described(ui.button(icon="fit_screen", on_click=restore_automatic).props("flat round dense color=grey"),
                              "Ajustar inicio y fin automáticamente").set_enabled(bool(project))
                with ui.element("div").classes("vs-timeline"):
                    if project:
                        tracks()
                    else:
                        ui.html(timeline_html(Project("", clips=[]), None, controls=False), sanitize=False).classes("w-full")
            with ui.element("div").classes("vs-history"):
                if project:
                    history_panel()
                else:
                    with ui.element("div").classes("vs-history-heading"):
                        ui.label("Historial").classes("font-semibold")
                        with ui.row().classes("gap-1"):
                            ui.button(icon="undo").props("flat round dense").set_enabled(False)
                            ui.button(icon="redo").props("flat round dense").set_enabled(False)
                    ui.label("Sin movimientos").classes("text-gray-500 text-sm")
        if project:
            ui.label("Shift + clic o arrastre desde un hueco para seleccionar. Arrastra o usa ← → para mover. Delete elimina la selección. "
                     "Clic en la línea para situar el cursor. Usa Marcar inicio o fin para delimitar el vídeo.").classes("text-gray-500 text-sm")
        else:
            ui.label("Crea o abre un proyecto para activar el montaje.").classes("text-gray-500 text-sm")

    with ui.dialog() as details_dialog, ui.card().classes("vs-modal"):
        details()
    with ui.element("div").classes("vs-editor"):
        editor()
    with ui.element("div").classes("flex-none w-full px-4 py-2 bg-slate-800 text-white").props(
            'role="status" aria-live="polite"'):
        with ui.row().classes("w-full items-center justify-between gap-2"):
            operation_message = ui.label("Sin operaciones pendientes").classes("whitespace-pre-wrap")
            cancel_button = ui.button("Cancelar", icon=RENDER_OPERATIONS["cancel_render"].icon,
                                      on_click=cancel_render).props("flat dense color=white")
            cancel_button.set_visibility(False)
        operation_bar = ui.linear_progress(value=0, show_value=False).classes("w-full").props("data-operation-progress")
        operation_bar.set_visibility(False)


def main():
    from video_studio.platform_tools import refresh_tool_path
    refresh_tool_path()
    ui.page("/")(build_editor)
    ui.run(host="127.0.0.1", port=int(os.environ.get("VIDEO_STUDIO_PORT", "8080")),
           title="Video Studio", reload=False)


if __name__ == "__main__":
    main()
