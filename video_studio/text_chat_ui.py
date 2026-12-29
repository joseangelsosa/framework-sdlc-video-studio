"""Chat de texto con configuración explícita de conexión."""
from nicegui import run as background, ui

from video_studio import app_settings
from video_studio.openai_creation import CreationError, OpenAICreation


def open_text_chat(get_prompt, import_package):
    state = {"client": None, "messages": [], "busy": False}

    def status(text, color="text-grey"):
        connection_status.text = text
        connection_status.classes(replace=color)

    def configure():
        if state["busy"]:
            return False
        try:
            config = app_settings.ai_connection()
            prompt = get_prompt()
            if state["client"] and state.get("configuration") == config and state.get("instructions") == prompt:
                return True
            models = config["models"] or ([config["model"]] if config["model"] else [])
            selected = model_select.value if model_select.value in models else (models[0] if models else None)
            if config["mode"] == "corporate":
                if not all(config[field] for field in ("base_url", "key", "model")):
                    raise CreationError("Configura la conexión de IA en Preferencias de aplicación.")
                client = OpenAICreation(key=config["key"], model=selected, base_url=config["base_url"],
                    responses_path=config["responses_path"], containers_path=config["containers_path"],
                    auth_header=config["auth_header"], bearer=config["bearer"])
            else:
                client = OpenAICreation(model=selected)
                if not client.key:
                    raise CreationError("Configura OPENAI_API_KEY en el entorno de Video Studio.")
            model_select.set_options(models or [client.model], value=selected or client.model)
            previous_config = state.get("configuration", {})
            same_connection = (
                state["client"] is not None
                and state.get("instructions") == prompt
                and {k: v for k, v in previous_config.items() if k not in ("models", "model")}
                == {k: v for k, v in config.items() if k not in ("models", "model")}
            )
            state["client"] = client
            if not same_connection:
                state["messages"].clear()
                messages.clear()
            state["archive"] = None
            download.set_visibility(False)
            load.set_visibility(False)
            state["instructions"] = prompt
            state["configuration"] = config
            status("Configurado · conexión pendiente de prueba", "text-warning")
            return True
        except (ValueError, TypeError, OSError) as exc:
            state["client"] = None
            status(str(exc), "text-negative")
            return False

    def select_model(event):
        if state["client"] and event.value:
            state["client"].model = event.value
            status("Modelo seleccionado · " + event.value, "text-warning")

    def add_message(role, text):
        with messages:
            ui.chat_message(text=text, name="Tú" if role == "user" else "IA",
                            sent=role == "user").classes("w-full")

    async def send(probe=False):
        if state["busy"]:
            return
        if not state["client"]:
            status("Aplica la configuración antes de enviar.", "text-warning")
            return
        if not configure():
            return
        text = "Responde únicamente OK." if probe else (entry.value or "").strip()
        if not text:
            return
        state["busy"] = True
        entry.disable()
        model_select.disable()
        generate.disable()
        send_button.disable()
        test_button.disable()
        apply_button.disable()
        new_button.disable()
        status("Enviando prueba…" if probe else "Enviando mensaje · esperando respuesta…", "text-warning")
        if not probe:
            state["archive"] = None
            download.set_visibility(False)
            load.set_visibility(False)
        history = [] if probe else list(state["messages"])
        history.append(("user", text))
        if not probe:
            add_message("user", text)
        try:
            answer = await background.io_bound(state["client"].text_turn,
                                               "Responde solo con texto." if probe else
                                               state["instructions"] + "\nResponde únicamente con texto en este chat.", history)
            status("Conectado · respuesta recibida", "text-positive")
            if not probe:
                state["messages"] = history + [("assistant", answer)]
                add_message("assistant", answer)
                entry.value = ""
        except (ValueError, OSError, KeyError) as exc:
            if not probe:
                messages.clear()
                for role, message in state["messages"]:
                    add_message(role, message)
            status("Error de conexión · " + str(exc), "text-negative")
        finally:
            state["busy"] = False
            entry.enable()
            model_select.enable()
            for button in (send_button, test_button, apply_button, new_button, generate):
                button.enable()

    async def generate_archive():
        if state["busy"]:
            return
        if not configure():
            status("Aplica la configuración antes de generar.", "text-warning")
            return
        if not state["messages"]:
            status("Completa primero la conversación de creación.", "text-warning")
            return
        state["busy"] = True
        state["archive"] = None
        download.set_visibility(False)
        load.set_visibility(False)
        for button in (send_button, test_button, apply_button, new_button, generate):
            button.disable()
        entry.disable()
        model_select.disable()
        client = state["client"]
        status("Generando imágenes y preparando ZIP…", "text-warning")
        try:
            client.previous = None
            client.images.clear()
            client.references.clear()
            history = "\n".join(("Usuario" if role == "user" else "IA") + ": " + text
                                 for role, text in state["messages"])
            await background.io_bound(client.turn, state["instructions"] + "\nConversación aprobada:\n" +
                history + "\nGenera las imágenes necesarias con image_generation siguiendo el contrato.")
            _, archive = await background.io_bound(client.turn,
                "Con el guion acordado y las imágenes generadas, crea el ZIP con Code Interpreter. "
                "Incluye AIDT_Video.json versión 2 y todas las imágenes referenciadas. "
                "Devuelve el enlace al ZIP del contenedor.", (), True)
            if not archive:
                raise CreationError("El servicio no devolvió un ZIP. Comprueba el acceso a imágenes y contenedores.")
            state["archive"] = archive
            download.set_visibility(True)
            load.set_visibility(True)
            status("ZIP validado · disponible para cargar", "text-positive")
        except (ValueError, OSError, KeyError) as exc:
            status("Error al generar ZIP · " + str(exc), "text-negative")
        finally:
            await background.io_bound(client.close)
            client.previous = None
            client.images.clear()
            state["busy"] = False
            entry.enable()
            model_select.enable()
            for button in (send_button, test_button, apply_button, new_button, generate):
                button.enable()

    async def load_archive():
        if state.get("archive") and not state["busy"]:
            await import_package(state["archive"])

    def new_chat():
        if not state["busy"]:
            state["messages"].clear()
            state["archive"] = None
            download.set_visibility(False)
            load.set_visibility(False)
            messages.clear()
            entry.value = ""
            status("Conversación vacía · conexión configurada" if state["client"] else "Sin configurar")

    with ui.dialog().props("persistent") as dialog, ui.card().classes("w-full max-w-4xl max-h-[92vh] overflow-auto"):
        ui.label("Chat de texto con IA").classes("text-xl font-bold")
        ui.label("La conexión se configura en Preferencias de aplicación → Conexión de IA.").classes("text-sm")
        model_select = ui.select([], label="Modelo", on_change=select_model).classes("w-full")
        with ui.row():
            test_button = ui.button("Probar conexión", on_click=lambda: send(True)).props("outline")
            apply_button = ui.button("Recargar configuración", on_click=configure).props("flat")
        connection_status = ui.label("Sin configurar").props("role=status aria-live=polite")
        messages = ui.column().classes("w-full min-h-32 max-h-[45vh] overflow-auto")
        entry = ui.textarea("Escribe tu mensaje").props("rows=2").classes("w-full")
        with ui.row():
            send_button = ui.button("Enviar", icon="send", on_click=lambda: send())
            new_button = ui.button("Nueva conversación", on_click=new_chat).props("outline")
            generate = ui.button("Generar ZIP", on_click=generate_archive).props("outline")
            download = ui.button("Descargar ZIP", on_click=lambda: ui.download(state["archive"], "VideoStudio-IA.zip"))
            load = ui.button("Cargar ZIP", on_click=load_archive)
            download.set_visibility(False)
            load.set_visibility(False)
            ui.button("Cerrar", on_click=dialog.close).props("flat")
    dialog.refresh_connection = configure
    configure()
    dialog.open()
    return dialog
