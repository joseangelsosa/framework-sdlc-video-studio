"""Conversación de creación y recuperación de paquetes mediante la API de OpenAI."""
import base64
import json
import mimetypes
import os
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from uuid import uuid4

from video_studio.package_import import MAX_ZIP, read_package


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def urlopen(request, timeout):
    return build_opener(NoRedirect()).open(request, timeout=timeout)


class CreationError(ValueError):
    """Error de conexión o de respuesta que puede mostrarse al usuario."""


class OpenAICreation:
    def __init__(self, key=None, model=None, base_url="https://api.openai.com/v1",
                 responses_path="/responses", containers_path="/containers", auth_header="Authorization",
                 bearer=True):
        if any(ord(c) < 33 or ord(c) > 126 for c in base_url + responses_path + containers_path):
            raise CreationError("La URL y las rutas deben contener caracteres válidos.")
        try:
            parsed = urlsplit(base_url)
            parsed.port
        except ValueError as exc:
            raise CreationError("La URL base no es válida.") from exc
        if (parsed.scheme != "https" and not (parsed.scheme == "http" and parsed.hostname in ("localhost", "127.0.0.1", "::1"))
                or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment):
            raise CreationError("La URL base debe usar HTTPS y no incluir credenciales, consulta ni fragmento.")
        for path in (responses_path, containers_path):
            if (not path.startswith("/") or path.startswith("//") or ".." in urlsplit(path).path.split("/")
                    or urlsplit(path).scheme or urlsplit(path).fragment or "\\" in path):
                raise CreationError("Las rutas deben ser relativas a la URL base y comenzar por /.")
        if "?" in containers_path:
            raise CreationError("La ruta de contenedores no admite parámetros de consulta.")
        if auth_header.lower() in ("host", "content-type", "content-length", "cookie", "connection"):
            raise CreationError("La cabecera de autenticación está reservada.")
        if not auth_header or any(not (c.isascii() and (c.isalnum() or c in "-_")) for c in auth_header):
            raise CreationError("La cabecera de autenticación no es válida.")
        self.base_url = base_url.rstrip("/")
        self.responses_path = responses_path
        self.containers_path = containers_path.rstrip("/")
        self.auth_header = auth_header
        self.bearer = bearer
        self.key = key or os.environ.get("OPENAI_API_KEY", "")
        if self.key and any(ord(character) < 33 or ord(character) > 126 for character in self.key):
            raise CreationError("OPENAI_API_KEY contiene caracteres inválidos.")
        self.model = model or os.environ.get("VIDEO_STUDIO_OPENAI_MODEL", "gpt-6.2-sol")
        self.container = None
        self.previous = None
        self.images = []
        self.references = []

    def headers(self):
        return {self.auth_header: ("Bearer " if self.bearer else "") + self.key}

    def request(self, path, payload=None, binary=False):
        if not self.key:
            raise CreationError("Configura OPENAI_API_KEY antes de iniciar Video Studio.")
        data = json.dumps(payload).encode() if payload is not None else None
        request = Request(self.base_url + path, data=data,
                          headers={**self.headers(), "Content-Type": "application/json"})
        try:
            with urlopen(request, timeout=300) as response:
                body = response.read(MAX_ZIP + 1)
        except HTTPError as exc:
            raise CreationError(f"OpenAI devolvió un error HTTP {exc.code}. Revisa la clave, el modelo y los permisos.") from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise CreationError("No se pudo completar la conexión con OpenAI. Comprueba la red antes de reintentar.") from exc
        if binary:
            if len(body) > MAX_ZIP:
                raise CreationError("El archivo supera el límite de 100 MiB.")
            return body
        return json.loads(body)

    def text_turn(self, instructions, messages):
        """Envía únicamente texto y devuelve el contenido visible de Responses."""
        response = self.request(self.responses_path, {
            "model": self.model,
            "instructions": instructions,
            "input": [{"role": role, "content": text} for role, text in messages],
            "store": False,
        })
        if response.get("status") in ("failed", "incomplete", "cancelled"):
            raise CreationError("El servicio devolvió una respuesta incompleta.")
        parts = []
        for item in response.get("output", []):
            for part in item.get("content", []):
                if part.get("type") == "output_text":
                    parts.append(part.get("text", ""))
                elif part.get("type") == "refusal":
                    parts.append(part.get("refusal", ""))
        if not parts:
            raise CreationError("El servicio respondió sin texto. Comprueba el formato de Responses del middleware.")
        return "\n".join(parts)

    def upload(self, name, data):
        boundary = uuid4().hex
        header = (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{name}"\r\n'
                  'Content-Type: application/octet-stream\r\n\r\n').encode()
        request = Request(f"{self.base_url}{self.containers_path}/{self.container}/files",
                          data=header + data + f"\r\n--{boundary}--\r\n".encode(),
                          headers={**self.headers(),
                                   "Content-Type": "multipart/form-data; boundary=" + boundary})
        try:
            with urlopen(request, timeout=300) as response:
                return json.load(response)["path"]
        except (HTTPError, URLError, TimeoutError, OSError) as exc:
            raise CreationError("No se pudo transferir una imagen al entorno de empaquetado.") from exc

    def turn(self, message, attachments=(), package=False):
        if package:
            self.close()
            self.container = self.request(self.containers_path, {"name": "Video Studio"})["id"]
        content = [{"type": "input_text", "text": message}]
        for name, data in attachments:
            mime = mimetypes.guess_type(name)[0] or "application/octet-stream"
            encoded = base64.b64encode(data).decode()
            if mime in ("image/png", "image/jpeg", "image/webp"):
                self.references.append((name, data))
                content.append({"type": "input_image", "image_url": f"data:{mime};base64,{encoded}"})
            elif mime == "text/plain":
                content.append({"type": "input_text", "text": data.decode("utf-8-sig")})
            elif mime == "application/pdf":
                content.append({"type": "input_file", "filename": name,
                                "file_data": f"data:{mime};base64,{encoded}"})
            else:
                raise CreationError("Formato de contexto incompatible. Usa TXT, PDF, PNG, JPEG o WebP.")
        if package and (self.images or self.references):
            paths = [self.upload(f"generada_{index}.png", image) for index, image in enumerate(self.images)]
            for index, (name, image) in enumerate(self.references):
                extension = os.path.splitext(name)[1].lower()
                paths.append(self.upload(f"referencia_{index}{extension}", image))
            content.append({"type": "input_text", "text": "Imágenes disponibles en el contenedor: " +
                            json.dumps(paths) + ". Usa estos archivos en el ZIP."})
        payload = {"model": self.model, "input": [{"role": "user", "content": content}],
                   "tools": ([{"type": "code_interpreter", "container": self.container}] if package
                             else [{"type": "image_generation"}])}
        if self.previous:
            payload["previous_response_id"] = self.previous
        response = self.request(self.responses_path, payload)
        if response.get("status") in ("failed", "incomplete", "cancelled"):
            raise CreationError("OpenAI no completó la respuesta. Revisa el consumo antes de reintentar.")
        self.previous = response["id"]
        messages = []
        archive = None
        for item in response.get("output", []):
            if item.get("type") == "image_generation_call" and item.get("result"):
                self.images.append(base64.b64decode(item["result"]))
            for part in item.get("content", []):
                if part.get("type") == "output_text":
                    messages.append(part.get("text", ""))
                elif part.get("type") == "refusal":
                    messages.append(part.get("refusal", ""))
                for annotation in part.get("annotations", []):
                    if (annotation.get("type") == "container_file_citation"
                            and annotation.get("filename", "").lower().endswith(".zip")):
                        container = annotation["container_id"]
                        if container != self.container:
                            raise CreationError("El ZIP pertenece a otro entorno.")
                        archive = self.request(f"{self.containers_path}/{container}/files/{annotation['file_id']}/content",
                                               binary=True)
        if archive is not None:
            read_package(archive)
        return "\n".join(messages), archive

    def close(self):
        if self.container:
            request = Request(f"{self.base_url}{self.containers_path}/{self.container}", method="DELETE",
                              headers=self.headers())
            try:
                with urlopen(request, timeout=30):
                    pass
            except (HTTPError, URLError, TimeoutError, OSError):
                pass
            self.container = None
