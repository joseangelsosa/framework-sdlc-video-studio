"""Asistente de conversación para crear un paquete de imágenes con OpenAI."""
from nicegui import run as background, ui

from video_studio.openai_creation import CreationError, OpenAICreation

MAX_CONTEXT = 10 * 1024 * 1024


def open_creation_dialog(get_prompt, import_package):
    conversation = {"client": None, "attachments": [], "busy": False, "archive": None, "prompt": None}

    def reset():
        if conversation["client"]:
            conversation["client"].close()
        conversation.update(client=None, attachments=[], archive=None, prompt=None)

    def close():
        dialog.close()

    async def add_file(event):
        if conversation["client"] or conversation["busy"]:
            ui.notify("Inicia una conversación nueva para cambiar los archivos.", type="warning")
            return
        conversation["busy"] = True
        try:
            data = await event.file.read()
        finally:
            conversation["busy"] = False
        if sum(len(item[1]) for item in conversation["attachments"]) + len(data) > MAX_CONTEXT:
            ui.notify("El contexto adjunto supera 10 MiB.", type="negative")
            return
        conversation["attachments"].append((event.file.name, data))
        files.text = ", ".join(name for name, _ in conversation["attachments"])

    async def send(kind):
        if conversation["busy"]:
            return
        if not consent.value:
            ui.notify("Confirma el envío del contexto al destino seleccionado.", type="warning")
            return
        if kind == "start" and conversation["client"]:
            return
        if kind != "start" and not conversation["client"]:
            return
        if conversation["client"] and conversation["prompt"] != get_prompt():
            ui.notify("El perfil ha cambiado. Inicia una conversación nueva.", type="warning")
            return
        if kind == "reply" and not reply.value.strip():
            return
        conversation["busy"] = True
        conversation["archive"] = None
        download.set_visibility(False)
        load.set_visibility(False)
        status.text = "Consultando a OpenAI…"
        try:
            if kind == "start":
                if connection.value == "corporate":
                    if not endpoint.value or not api_key.value or not model.value:
                        raise CreationError("Indica la URL base, la clave y el modelo del middleware.")
                    client = OpenAICreation(key=api_key.value, model=model.value or None,
                        base_url=endpoint.value.strip(), responses_path=responses_path.value.strip(),
                        containers_path=containers_path.value.strip(), auth_header=header.value.strip(),
                        bearer=bearer.value)
                else:
                    client = OpenAICreation()
                if not client.key:
                    raise CreationError("Configura OPENAI_API_KEY antes de iniciar Video Studio.")
                message = (get_prompt() + "\nContexto aportado por la persona:\n" + context.value +
                           "\nHaz primero las preguntas necesarias. Espera la confirmación para generar el paquete.")
                attachments = tuple(conversation["attachments"])
            else:
                client = conversation["client"]
                message = reply.value if kind == "reply" else (
                    "El contenido está aprobado. Genera las imágenes que falten con image_generation. "
                    "Respeta el contrato y el guion acordados. Prepara los recursos para el ZIP.")
                attachments = ()
            text, archive = await background.io_bound(client.turn, message, attachments)
            if kind == "start":
                conversation["client"] = client
                conversation["prompt"] = get_prompt()
                context.disable()
                upload.disable()
                connection.disable()
                for field in (endpoint, responses_path, containers_path, header, bearer, api_key, model):
                    field.disable()
            if kind == "package":
                if text:
                    transcript.push("OpenAI: " + text)
                text, archive = await background.io_bound(
                    client.turn,
                    "Empaqueta con Code Interpreter el contrato AIDT_Video.json v2 y las imágenes "
                    "disponibles indicadas, con nombres coincidentes. Incluye apertura y cierre. "
                    "Devuelve el archivo ZIP descargable mediante un enlace al archivo del contenedor.",
                    (), True)
            if kind == "reply":
                transcript.push("Tú: " + reply.value)
                reply.value = ""
            if text:
                transcript.push("OpenAI: " + text)
            if archive:
                conversation["archive"] = archive
                download.set_visibility(True)
                load.set_visibility(True)
            if kind == "package" and not archive:
                status.text = "OpenAI no devolvió un ZIP válido. Puedes pedir una corrección y reintentar."
            else:
                status.text = "ZIP validado y disponible." if archive else "Puedes responder o solicitar el ZIP."
        except (ValueError, OSError, KeyError) as exc:
            status.text = str(exc)
            ui.notify(str(exc), type="negative")
        finally:
            conversation["busy"] = False

    async def restart():
        if conversation["busy"]:
            return
        conversation["busy"] = True
        try:
            await background.io_bound(reset)
        finally:
            conversation["busy"] = False
        context.enable()
        upload.enable()
        connection.enable()
        for field in (endpoint, responses_path, containers_path, header, bearer, api_key, model):
            field.enable()
        api_key.value = ""
        context.value = ""
        consent.value = False
        transcript.clear()
        files.text = ""
        upload.reset()
        reply.value = ""
        download.set_visibility(False)
        load.set_visibility(False)
        status.text = "Conversación nueva."

    async def load_archive():
        if conversation["prompt"] != get_prompt():
            ui.notify("El perfil ha cambiado. Inicia una conversación nueva.", type="warning")
            return
        if conversation["archive"] and not conversation["busy"]:
            await import_package(conversation["archive"])

    with ui.dialog().props("persistent") as dialog, ui.card().classes("w-full max-w-3xl max-h-[90vh] overflow-auto"):
        ui.label("Crear con OpenAI").classes("text-xl font-bold")
        ui.label("El acceso directo usa OPENAI_API_KEY del entorno.")
        connection = ui.radio({"direct": "OpenAI directo", "corporate": "Middleware corporativo"},
                              value="direct", on_change=lambda e: connection_fields.set_visibility(e.value == "corporate"))
        with ui.column().classes("w-full") as connection_fields:
            endpoint = ui.input("URL base del middleware", placeholder="https://gateway.empresa.example/openai/v1").classes("w-full")
            responses_path = ui.input("Ruta de Responses", value="/responses").classes("w-full")
            containers_path = ui.input("Ruta de contenedores", value="/containers").classes("w-full")
            header = ui.input("Cabecera de autenticación", value="Authorization").classes("w-full")
            bearer = ui.checkbox("Enviar prefijo Bearer", value=True)
            api_key = ui.input("Clave del middleware", password=True, password_toggle_button=True).classes("w-full")
            model = ui.input("Modelo del middleware", value="").classes("w-full")
        connection_fields.set_visibility(False)
        context = ui.textarea("Contexto, objetivo y materiales").classes("w-full")
        upload = ui.upload(label="Añadir contexto", multiple=True, auto_upload=True, max_file_size=MAX_CONTEXT,
                  on_upload=add_file).props("accept=.txt,.pdf,.png,.jpg,.jpeg,.webp")
        files = ui.label("")
        consent = ui.checkbox("Confirmo el envío del prompt y los materiales al destino seleccionado")
        transcript = ui.log(max_lines=200).classes("w-full h-48 whitespace-pre-wrap")
        reply = ui.textarea("Respuesta a la IA").classes("w-full")
        status = ui.label("")
        with ui.column().classes("w-full"):
            with ui.row():
                ui.button("Enviar prompt", on_click=lambda: send("start"))
                ui.button("Responder", on_click=lambda: send("reply"))
                ui.button("Generar ZIP", on_click=lambda: send("package"))
                ui.button("Nueva conversación", on_click=restart)
            download = ui.button("Descargar ZIP", on_click=lambda: ui.download(
                conversation["archive"], "VideoStudio-IA.zip"))
            load = ui.button("Cargar ZIP", on_click=load_archive)
            download.set_visibility(False)
            load.set_visibility(False)
            ui.button("Cerrar", on_click=close).props("flat")
    dialog.open()
    return dialog
