"""Configuración editable de la aplicación y sus instrucciones."""
from copy import deepcopy
from html import escape

from nicegui import run as background, ui

from video_studio import app_settings, narration, prompt_profiles
from video_studio.fade_colors import picker_color, stored_color
from video_studio.render import RESOLUTIONS
from video_studio.voice_settings_ui import AutomaticVoices, FixedVoiceDraft


SETTINGS_CSS = """
        .vs-settings-dialog { width: min(960px, 96vw); max-width: 96vw !important;
          height: min(760px, 92dvh); max-height: 92dvh !important; padding: 0 !important;
          display: flex; flex-direction: column; flex-wrap: nowrap; gap: 0 !important;
          overflow: hidden; }
        .vs-settings-header, .vs-settings-footer { flex: 0 0 auto; width: 100%; padding: 16px 20px; }
        .vs-settings-header { border-bottom: 1px solid #8885; }
        .vs-settings-footer { border-top: 1px solid #8885; display: flex; align-items: center;
          justify-content: flex-end; gap: 8px; flex-wrap: wrap; }
        .vs-settings-body { display: grid; grid-template-columns: 220px minmax(0, 1fr);
          flex: 1 1 0; min-height: 0; width: 100%; gap: 0 !important; }
        .vs-settings-nav { padding: 12px; border-right: 1px solid #8885; overflow: auto;
          gap: 6px !important; flex-wrap: nowrap; }
        .vs-settings-nav .q-btn { width: 100%; min-height: 44px; height: auto;
          text-transform: none; text-align: left; }
        .vs-settings-nav .q-btn__content { justify-content: flex-start; flex-wrap: nowrap;
          white-space: normal; }
        .vs-settings-active { background: #1976d233 !important; box-shadow: inset 3px 0 #42a5f5; }
        .vs-settings-content { min-width: 0; min-height: 0; overflow: auto; padding: 20px;
          display: block; }
        .vs-settings-panel, .vs-settings-field { width: 100%; min-width: 0; gap: 8px !important; }
        .vs-settings-panel { gap: 18px !important; }
        .vs-settings-label { white-space: normal; overflow-wrap: anywhere; font-weight: 500; }
        .vs-settings-field .q-field__label { display: none; }
        .vs-settings-panel .q-checkbox__label { white-space: normal; }
        .vs-settings-subnav { display: flex; flex-wrap: wrap; gap: 6px; width: 100%; }
        .vs-settings-subnav .q-btn { text-transform: none; white-space: normal; }
        .vs-settings-subpanel { width: 100%; gap: 14px !important; }
        .vs-settings-description { opacity: .8; white-space: normal; }
        @media (max-width: 700px) {
          .vs-settings-body { display: flex; flex-direction: column; flex-wrap: nowrap; }
          .vs-settings-nav { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr));
            flex: 0 0 auto; max-height: 30dvh; border-right: 0; border-bottom: 1px solid #8885; }
          .vs-settings-content { flex: 1 1 0; padding: 12px; }
          .vs-settings-header, .vs-settings-footer { padding: 10px 12px; }
        }
"""


def create_settings_dialog(preferences, persist, profiles, open_profiles, open_help, notify):
    prompt_fields = {
        "general": "General", "visual_guidance": "Guía visual", "images": "Guion desde imágenes",
        "session_legacy": "Sesión con vídeo", "session_metadata": "Sesión con metadatos",
        "session_mixed": "Sesión con visuales", "visual_policies.original.instructions": "Priorizar original",
        "visual_policies.generated.instructions": "Generar visuales",
    }
    selected_prompt = {"key": "general", "original": None}
    profile_baseline = {}
    opened_preferences = {}
    opened_ai = {}
    opened_ai_snapshot = None
    voice_draft = None

    def get_field(data, key):
        for part in key.split("."):
            data = data[part]
        return data

    def set_field(data, key, value):
        parts = key.split(".")
        for part in parts[:-1]:
            data = data[part]
        data[parts[-1]] = value

    def load_prompt(key):
        try:
            texts = prompt_profiles.instructions()
            selected_prompt["key"] = key
            instruction.value = get_field(texts, key)
            selected_prompt["original"] = instruction.value
        except (ValueError, KeyError, TypeError) as exc:
            notify(str(exc), type="negative")

    def save_prompt():
        try:
            if not isinstance(instruction.value, str) or not instruction.value.strip() or len(instruction.value) > 100000:
                raise ValueError("Instrucción inválida")
            texts = app_settings.prompt_settings()
            current = get_field(texts, selected_prompt["key"])
            if current != selected_prompt["original"] and current != instruction.value:
                raise ValueError("La instrucción cambió en otra pestaña. Vuelve a abrirla.")
            set_field(texts, selected_prompt["key"], instruction.value)
            app_settings.write("prompts.json", texts)
            selected_prompt["original"] = instruction.value
            notify("Instrucción guardada", type="positive")
        except (OSError, ValueError, KeyError, TypeError) as exc:
            notify(str(exc), type="negative")

    def restore_prompt():
        instruction.value = get_field(app_settings.read_default("prompts.json"), selected_prompt["key"])

    def open_prompt_editor():
        prompt_select.value = "general"
        load_prompt("general")
        prompt_dialog.open()

    with ui.dialog() as prompt_dialog, ui.card().classes("w-full max-w-3xl max-h-[90vh] overflow-auto"):
        ui.label("Prompts").classes("text-xl font-bold")
        prompt_select = ui.select(prompt_fields, value="general", label="Instrucción",
                                  on_change=lambda e: load_prompt(e.value)).classes("w-full")
        instruction = ui.textarea("Instrucción").props("rows=16").classes("w-full")
        ui.label("La aplicación añade las reglas del contrato al copiar el prompt.")
        with ui.row():
            ui.button("Guardar instrucción", on_click=save_prompt)
            ui.button("Restaurar instrucción incluida", on_click=restore_prompt).props("outline")
            ui.button("Cerrar", on_click=prompt_dialog.close).props("flat")

    def ai_values():
        models = list(dict.fromkeys(line.strip() for line in (ai_models.value or "").splitlines() if line.strip()))
        return {"mode": ai_mode.value, "base_url": ai_base.value.strip(),
                "responses_path": ai_route.value.strip(), "containers_path": ai_containers.value.strip(),
                "auth_header": ai_header.value.strip(), "bearer": ai_bearer.value,
                "key": ai_key.value, "model": models[0] if models else "", "models": models}

    async def test_ai_connection():
        from video_studio.openai_creation import CreationError, OpenAICreation

        values = ai_values()
        test_ai_button.disable()
        ai_test_status.set_text("Enviando prueba y esperando respuesta…")
        try:
            if values["mode"] == "corporate":
                if not all(values[key] for key in ("base_url", "key", "model")):
                    raise CreationError("Completa la URL, la clave y el modelo.")
                client = OpenAICreation(key=values["key"], model=values["model"],
                    base_url=values["base_url"], responses_path=values["responses_path"],
                    containers_path=values["containers_path"], auth_header=values["auth_header"],
                    bearer=values["bearer"])
            else:
                client = OpenAICreation(model=values["model"] or None)
                if not client.key:
                    raise CreationError("Configura OPENAI_API_KEY en el entorno de Video Studio.")
            answer = await background.io_bound(client.text_turn, "Responde brevemente con texto.",
                                               [("user", "Responde únicamente OK.")])
            ai_test_status.set_text("Conectado · respuesta recibida: " + answer[:200])
            ai_test_status.classes(replace="text-positive")
        except (ValueError, OSError, KeyError) as exc:
            ai_test_status.set_text("Error de conexión · " + str(exc))
            ai_test_status.classes(replace="text-negative")
        finally:
            test_ai_button.enable()

    def save_form():
        try:
            numbers = {"video": (scale,), "audio": (voice_volume, music_volume, video_volume),
                       "subtitles": (subtitle_size, opacity),
                       "voice": tuple(s for _, s in automatic.controls.values())
                       if voice_language.value == "auto" else (speed,)}
            for section, controls in numbers.items():
                if all(control.value is not None for control in controls):
                    continue
                show_group("projects")
                show_project_section(section)
                error_label.set_text("Completa los valores numéricos del grupo seleccionado.")
                error_label.set_visibility(True)
                return
            try:
                start_value, end_value = stored_color(start.value), stored_color(end.value)
            except ValueError as exc:
                show_group("projects")
                show_project_section("video")
                error_label.set_text(str(exc))
                error_label.set_visibility(True)
                return
            sync_profiles()
            updated = deepcopy(opened_preferences)
            updated.update(theme=theme.value, language=language.value)
            updated["tools"] = {"ffmpeg": ffmpeg.value.strip(), "ffprobe": ffprobe.value.strip(),
                                "kokoro_python": python.value.strip()}
            updated["paths"] = {"projects": projects_path.value.strip(), "exports": exports_path.value.strip()}
            p = updated["new_project"]
            p.update(resolution=resolution.value, scale=int(scale.value or 0),
                     voice_volume=voice_volume.value / 100, music_volume=music_volume.value / 100,
                     video_volume=video_volume.value / 100, music_enabled=music_enabled.value,
                     subtitles_enabled=subtitles_enabled.value, video_enabled=video_enabled.value,
                     start_color=start_value, end_color=end_value, subtitle_size=subtitle_size.value,
                     subtitle_color=subtitle_color.value, subtitle_opacity=opacity.value / 100)
            p["narration_defaults"] = narration.make_voice_defaults(
                voice_language.value, voice.value, speed.value, automatic.read())
            updated["preparation"] = {"image_profile": image_profile.value, "session_profile": session_profile.value,
                                      "visual_policy": policy.value}
            updated = app_settings.merge_settings_changes(opened_preferences, updated, preferences)
            try:
                app_settings.validate_settings(updated)
            except ValueError as exc:
                group = {
                    "Tema o idioma inválido": "general",
                    "Rutas de herramientas inválidas": "tools",
                    "Carpetas predeterminadas inválidas": "tools",
                    "Voz predeterminada inválida": "projects",
                    "Preparación predeterminada inválida": "preparation",
                }.get(str(exc), "projects")
                show_group(group)
                if group == "projects":
                    section = {"Nivel inválido": "audio", "Activación de pistas inválida": "audio",
                               "Configuración de proyecto inválida": "subtitles",
                               "Voz predeterminada inválida": "voice"}.get(str(exc), "video")
                    show_project_section(section)
                error_label.set_text(str(exc))
                error_label.set_visibility(True)
                return
            connection_values = app_settings.validate_ai_connection(ai_values())
            if app_settings.save_preferences_with_ai(updated, connection_values, persist,
                                                    previous_connection=opened_ai, snapshot=opened_ai_snapshot):
                dialog.close()
                notify("Configuración guardada", type="positive")
        except (ValueError, TypeError, KeyError, OSError) as exc:
            notify(str(exc), type="negative")

    def update_voice(event):
        lang = event.value
        voice_draft.change(lang)
        voice.set_enabled(lang != "auto")
        speed.set_enabled(lang != "auto")
        fixed_voice.set_visibility(lang != "auto")
        automatic.container.set_visibility(lang == "auto")

    def open_dialog():
        nonlocal opened_ai_snapshot
        opened_preferences.clear()
        opened_preferences.update(deepcopy(preferences))
        p = preferences["new_project"]
        try:
            opened_ai_snapshot = app_settings.ai_connection_snapshot()
            ai = app_settings.ai_connection()
        except ValueError as exc:
            notify(str(exc), type="negative")
            ai = app_settings.read_default("ai-connection.json")
        except OSError as exc:
            notify(str(exc), type="negative")
            opened_ai_snapshot = None
            ai = app_settings.read_default("ai-connection.json")
        opened_ai.clear()
        opened_ai.update(ai)
        ai_mode.value = ai["mode"]
        ai_base.value, ai_route.value = ai["base_url"], ai["responses_path"]
        ai_containers.value, ai_header.value = ai["containers_path"], ai["auth_header"]
        ai_bearer.value, ai_key.value = ai["bearer"], ai["key"]
        ai_models.value = "\n".join(ai["models"] or ([ai["model"]] if ai["model"] else []))
        ai_test_status.set_text("")
        theme.value, language.value = preferences["theme"], preferences["language"]
        ffmpeg.value = preferences["tools"]["ffmpeg"]
        ffprobe.value = preferences["tools"]["ffprobe"]
        python.value = preferences["tools"]["kokoro_python"]
        projects_path.value = preferences["paths"]["projects"]
        exports_path.value = preferences["paths"]["exports"]
        resolution.value, scale.value = p["resolution"], p["scale"]
        voice_volume.value, music_volume.value, video_volume.value = (
            p["voice_volume"] * 100, p["music_volume"] * 100, p["video_volume"] * 100)
        music_enabled.value, subtitles_enabled.value, video_enabled.value = (
            p["music_enabled"], p["subtitles_enabled"], p["video_enabled"])
        start.value, end.value = picker_color(p["start_color"]), picker_color(p["end_color"])
        subtitle_size.value, subtitle_color.value, opacity.value = (
            p["subtitle_size"], p["subtitle_color"], p["subtitle_opacity"] * 100)
        v = p["narration_defaults"]
        lang = v.get("language", "auto")
        automatic.load(v)
        voice_draft.language = "auto"
        voice_language.value = lang
        update_voice(type("Change", (), {"value": lang})())
        prep = preferences["preparation"]
        for control, mode, key, fallback in ((image_profile, "images", "image_profile", "imagenes"),
                                             (session_profile, "session", "session_profile", "demo-corta")):
            options = {k: item["title"] for k, item in profiles.items() if item["mode"] == mode}
            control.set_options(options, value=prep[key] if prep[key] in options else fallback)
            profile_baseline[key] = control.value
        policy.value = prep["visual_policy"]
        error_label.set_visibility(False)
        show_group("general")
        show_project_section("video")
        dialog.open()

    def sync_profiles():
        # El gestor guarda su selección inmediatamente. Conservar aquí las
        # selecciones que se hayan editado en este diálogo.
        for control, mode, key in ((image_profile, "images", "image_profile"),
                                   (session_profile, "session", "session_profile")):
            options = {k: item["title"] for k, item in profiles.items() if item["mode"] == mode}
            value = control.value
            if value == profile_baseline.get(key):
                preferred = preferences["preparation"][key]
                fallback = "imagenes" if mode == "images" else "demo-corta"
                value = preferred if preferred in options else (
                    fallback if fallback in options else next(iter(options), None))
                profile_baseline[key] = value
            opened_preferences["preparation"][key] = preferences["preparation"][key]
            control.set_options(options, value=value if value in options else None)

    groups = {
        "general": ("General", "tune"),
        "tools": ("Herramientas y carpetas", "folder"),
        "projects": ("Proyectos nuevos", "movie"),
        "preparation": ("Preparación", "auto_awesome"),
        "ai": ("Conexión de IA", "cloud"),
        "prompts": ("Prompts", "edit"),
    }
    panels, buttons, sections, section_buttons = {}, {}, {}, {}
    descriptions = {
        "general": "Tema e idioma de la aplicación.",
        "tools": "Ejecutables y carpetas de trabajo.",
        "projects": "Valores iniciales para los proyectos que crees.",
        "preparation": "Perfiles y prioridad de los visuales.",
        "ai": "Conexión local para conversar y generar contenido con IA.",
        "prompts": "Editores de instrucciones y archivos personales.",
    }

    def show_project_section(key):
        for name, panel in sections.items():
            panel.set_visibility(name == key)
            section_buttons[name].props(f'aria-current="{"page" if name == key else "false"}"')
            section_buttons[name].classes(add="vs-settings-active" if name == key else "",
                                          remove="vs-settings-active" if name != key else "")
        section_description.set_text({
            "video": "Resolución, escala y colores de fundido.",
            "audio": "Niveles y pistas de audio.",
            "subtitles": "Estilo y activación de subtítulos.",
            "voice": "Idioma, voces y velocidad de narración.",
        }[key])

    def show_group(key):
        if key == "preparation":
            sync_profiles()
        for name, panel in panels.items():
            panel.set_visibility(name == key)
            buttons[name].classes(add="vs-settings-active" if name == key else "",
                                  remove="vs-settings-active" if name != key else "")
            buttons[name].props(f'aria-current="{"page" if name == key else "false"}"')
        description.set_text(descriptions[key])

    def field(label, make_control):
        with ui.column().classes("vs-settings-field"):
            ui.label(label).classes("vs-settings-label")
            control = make_control().classes("w-full")
            # QSelect usa su propio label para nombrar el combobox interno.
            control.label = label
            return control.props(f'aria-label="{escape(label, quote=True)}"')

    ui.add_css(SETTINGS_CSS)
    with ui.dialog() as dialog, ui.card().classes("vs-settings-dialog"):
        with ui.element("div").classes("vs-settings-header"):
            ui.label("Preferencias de aplicación").classes("text-xl font-bold")
        with ui.element("div").classes("vs-settings-body"):
            with ui.column().classes("vs-settings-nav"):
                for key, (title, icon) in groups.items():
                    buttons[key] = ui.button(title, icon=icon, on_click=lambda _, k=key: show_group(k)).props("flat")
            with ui.element("div").classes("vs-settings-content"):
                description = ui.label().classes("vs-settings-description")
                with ui.column().classes("vs-settings-panel") as panels["general"]:
                    ui.label("General").classes("text-lg font-semibold")
                    theme = field("Tema", lambda: ui.select({"dark": "Oscuro", "light": "Claro"}))
                    language = field("Idioma de la interfaz", lambda: ui.select({"es": "ES", "en": "EN"}))
                with ui.column().classes("vs-settings-panel") as panels["tools"]:
                    ui.label("Herramientas y carpetas").classes("text-lg font-semibold")
                    ui.label("Herramientas").classes("font-semibold")
                    ffmpeg = field("FFmpeg", ui.input)
                    ffprobe = field("FFprobe", ui.input)
                    python = field("Python de Kokoro", ui.input)
                    ui.label("Carpetas predeterminadas").classes("font-semibold")
                    projects_path = field("Carpeta de proyectos", ui.input)
                    exports_path = field("Carpeta de exportación", ui.input)
                with ui.column().classes("vs-settings-panel") as panels["projects"]:
                    ui.label("Proyectos nuevos").classes("text-lg font-semibold")
                    section_names = {"video": ("Vídeo", "movie"), "audio": ("Audio", "volume_up"),
                                     "subtitles": ("Subtítulos", "subtitles"), "voice": ("Narración", "record_voice_over")}
                    with ui.element("div").classes("vs-settings-subnav"):
                        for key, (title, icon) in section_names.items():
                            section_buttons[key] = ui.button(title, icon=icon,
                                on_click=lambda _, k=key: show_project_section(k)).props("flat")
                    section_description = ui.label().classes("vs-settings-description")
                    with ui.column().classes("vs-settings-subpanel") as sections["video"]:
                        ui.label("Vídeo").classes("font-semibold")
                        resolution = field("Resolución final", lambda: ui.select(list(RESOLUTIONS)))
                        scale = field("Escala de la línea de tiempo", lambda: ui.number(min=1, max=160, precision=0))
                        start = field("Color de inicio", lambda: ui.color_input(preview=True))
                        end = field("Color de final", lambda: ui.color_input(preview=True))
                    with ui.column().classes("vs-settings-subpanel") as sections["audio"]:
                        ui.label("Audio").classes("font-semibold")
                        voice_volume = field("Volumen de voz", lambda: ui.number(min=0, max=100, suffix="%"))
                        music_volume = field("Volumen de música", lambda: ui.number(min=0, max=100, suffix="%"))
                        video_volume = field("Volumen de audio de vídeo", lambda: ui.number(min=0, max=100, suffix="%"))
                        music_enabled = ui.checkbox("Activar pista de música")
                        video_enabled = ui.checkbox("Activar audio de vídeo")
                    with ui.column().classes("vs-settings-subpanel") as sections["subtitles"]:
                        ui.label("Subtítulos").classes("font-semibold")
                        subtitles_enabled = ui.checkbox("Activar pista de subtítulos")
                        colors = {"black": "Negro", "white": "Blanco"}
                        subtitle_size = field("Tamaño de letra", lambda: ui.number(min=2, max=8, step=0.1))
                        subtitle_color = field("Color de texto", lambda: ui.select(colors))
                        opacity = field("Opacidad del fondo", lambda: ui.number(min=0, max=100, suffix="%"))
                    with ui.column().classes("vs-settings-subpanel") as sections["voice"]:
                        ui.label("Narración").classes("font-semibold")
                        voice_language = field("Idioma de narración", lambda: ui.select(
                            {"auto": "Idioma automático", **{k: k for k in narration.VOICES}}, on_change=update_voice))
                        with ui.column().classes("w-full") as fixed_voice:
                            voice = field("Voz predeterminada", lambda: ui.select(list(narration.VOICES["es"])))
                            speed = field("Velocidad", lambda: ui.number(min=0.5, max=2, step=0.1))
                        automatic = AutomaticVoices()
                        voice_draft = FixedVoiceDraft(automatic, voice, speed)
                with ui.column().classes("vs-settings-panel") as panels["preparation"]:
                    ui.label("Preparación").classes("text-lg font-semibold")
                    image_profile = field("Perfil de imágenes", lambda: ui.select({}))
                    session_profile = field("Perfil de sesión", lambda: ui.select({}))
                    for control in (image_profile, session_profile):
                        control.classes("vs-settings-profile").props('popup-content-class="vs-profile-options"')
                    policy = field("Prioridad de las imágenes", lambda: ui.select(
                        {k: p["title"] for k, p in prompt_profiles.VISUAL_POLICIES.items()}))
                with ui.column().classes("vs-settings-panel") as panels["ai"]:
                    ui.label("Conexión de IA").classes("text-lg font-semibold")
                    ai_mode = field("Tipo de conexión", lambda: ui.select(
                        {"direct": "OpenAI directo", "corporate": "Middleware corporativo"}))
                    ai_base = field("URL base del middleware", ui.input)
                    ai_route = field("Ruta de Responses", ui.input)
                    ai_containers = field("Ruta de contenedores", ui.input)
                    ai_header = field("Cabecera de autenticación", ui.input)
                    ai_bearer = ui.checkbox("Enviar prefijo Bearer")
                    ai_key = field("Clave del middleware", lambda: ui.input(password=True, password_toggle_button=True))
                    ai_models = field("Modelos de IA · uno por línea", lambda: ui.textarea().props("rows=4"))
                    ui.label("La clave se guarda en el archivo local ai-connection.json.").classes("text-sm")
                    test_ai_button = ui.button("Probar conexión", icon="wifi", on_click=test_ai_connection).props("outline")
                    ai_test_status = ui.label("").props("role=status aria-live=polite")
                with ui.column().classes("vs-settings-panel") as panels["prompts"]:
                    ui.label("Prompts").classes("text-lg font-semibold")
                    ui.button("Editar instrucciones", icon="edit", on_click=open_prompt_editor).props("outline")
                    ui.button("Perfiles de prompts", icon="view_module", on_click=open_profiles).props("outline")
                    ui.label("Los editores guardan sus cambios por separado.")
                    ui.label("Archivos personales")
                    ui.label(str(app_settings.config_directory())).classes("text-sm break-all").props("data-vs-user")
                    ui.button("Abrir ayuda de Video Studio", icon="help_outline",
                              on_click=lambda: open_help("app-settings")).props("flat")
        error_label = ui.label().classes("text-negative px-4")
        error_label.set_visibility(False)
        with ui.element("div").classes("vs-settings-footer"):
            ui.button("Cancelar", on_click=dialog.close).props("flat")
            ui.button("Guardar configuración", icon="save", on_click=save_form)
    return open_dialog
