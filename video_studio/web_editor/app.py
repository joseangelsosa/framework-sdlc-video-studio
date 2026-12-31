"""Servidor local del editor validado y recursos de sesión."""
import os
import asyncio
from contextlib import asynccontextmanager
import logging
from io import BytesIO
from copy import deepcopy
import webbrowser
import uvicorn
from pathlib import Path
import tempfile
import shutil
import time
from uuid import uuid4
from threading import RLock

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from video_studio.web_editor.session import WebSession
from video_studio.project_files import read_archive, project_filename
from video_studio.package_import import create_from_package
from video_studio.render import render_timeline

STATIC = Path(__file__).parent


class BrowserServer(uvicorn.Server):
    """Abre el navegador después de que este servidor haya reservado el puerto."""

    def __init__(self, config, browser_port=None):
        super().__init__(config)
        self.browser_port = browser_port

    async def startup(self, sockets=None):
        await super().startup(sockets=sockets)
        if self.started and self.browser_port is not None:
            try:
                opened = await asyncio.to_thread(webbrowser.open, f"http://127.0.0.1:{self.browser_port}/")
            except webbrowser.Error:
                opened = False
            if not opened:
                logging.getLogger(__name__).warning("No se pudo abrir el navegador automáticamente.")


def create_app():
    session = WebSession()

    @asynccontextmanager
    async def lifespan(app):
        try:
            yield
        finally:
            session.editor.close()

    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])
    lock = RLock()
    preparation = {}
    previews = {}
    progress_lock = RLock()
    progress_jobs = {}

    resource_token = session.editor.state["track_token"]

    def current_state(result=None):
        nonlocal resource_token
        token = session.editor.state["track_token"]
        if token != resource_token:
            previews.clear()
            folder = session.editor.workspace.path / "preparation"
            if folder.exists():
                shutil.rmtree(folder)
            preparation.clear()
            resource_token = token
        return result if result is not None else session.state()

    @app.middleware("http")
    async def local_requests(request, call_next):
        if request.url.path.startswith("/api/") and request.method != "GET":
            origin = request.headers.get("origin")
            if origin and origin != str(request.base_url).rstrip("/"):
                return JSONResponse({"error": "Origen no permitido"}, status_code=403)
            if request.headers.get("x-video-studio") != "1":
                return JSONResponse({"error": "Solicitud no permitida"}, status_code=403)
        return await call_next(request)

    @app.get("/api/panel-data")
    def panel_data():
        from video_studio import prompt_profiles, app_settings
        import json
        return dict(profiles=list(prompt_profiles.load_profiles().values()),
                    defaults=list(prompt_profiles.defaults().values()),
                    prompts=prompt_profiles.instructions(), defaultPrompts=app_settings.read_default("prompts.json"),
                    help=json.loads((STATIC.parent / "help_topics.json").read_text(encoding="utf-8")))

    @app.post("/api/panels")
    async def panels(request: Request):
        from video_studio import prompt_profiles, app_settings
        body = await request.json()
        with lock:
            try:
                if body["type"] == "profiles":
                    profiles = {p["id"]: prompt_profiles.validate_profile(p) for p in body["profiles"]}
                    prompt_profiles.save_profiles(profiles)
                elif body["type"] == "prompts":
                    current = prompt_profiles.instructions()
                    for key, value in body["values"].items():
                        if key in current and isinstance(current[key], str) and isinstance(value, str) and value.strip():
                            current[key] = value
                    app_settings.write("prompts.json", current)
                else:
                    raise ValueError("Panel desconocido")
                return {"ok": True}
            except (ValueError, KeyError, OSError) as exc:
                raise HTTPException(400, detail=str(exc)) from exc

    @app.get("/api/state")
    def state():
        with lock:
            return current_state()

    @app.post("/api/action")
    def action(body: dict):
        try:
            with lock:
                result = session.action(body["name"], body.get("data", {}))
                return current_state(result)
        except (ValueError, KeyError, TypeError, StopIteration, OSError, RuntimeError) as exc:
            raise HTTPException(400, detail=str(exc) or "Operación inválida") from exc

    @app.get("/api/thumbnail/{key}")
    def thumbnail(key: str):
        from video_studio.video_thumbnails import image_thumbnail, video_thumbnail
        try:
            with lock:
                if not session.project:
                    raise ValueError("Sin proyecto")
                clip = session.clip(key)
                if clip.kind not in ("image", "video"):
                    raise ValueError("Recurso inválido")
                scene = next(s for s in session.project.scenes if s.id == clip.scene_id)
                ref = getattr(scene, clip.kind)
                root = session.editor.root
                ffmpeg = session.preferences["tools"]["ffmpeg"]
                kind = clip.kind
            path = (video_thumbnail(root, ref, 0, ffmpeg) if kind == "video"
                    else image_thumbnail(root, ref))
            if not path:
                raise ValueError("Miniatura ausente")
            return FileResponse(path, media_type="image/png")
        except (ValueError, KeyError, StopIteration, OSError) as exc:
            raise HTTPException(404, detail="Miniatura ausente") from exc

    @app.get("/api/media/{key:path}")
    def media(key: str):
        try:
            with lock:
                if not session.project:
                    raise ValueError("Sin proyecto")
                path = session.media(key)
                if not path.is_file():
                    raise ValueError("Recurso ausente")
                return FileResponse(path)
        except (ValueError, KeyError, StopIteration, OSError) as exc:
            raise HTTPException(404, detail="Recurso ausente") from exc

    @app.post("/api/preview")
    def preview(body: dict):
        from video_studio.live_preview import prepare_media
        from video_studio.editor_session import fingerprint
        try:
            with lock:
                token, revision, key = body["token"], body["revision"], body["id"]
                if (token != session.editor.state["track_token"] or not session.project
                        or revision != fingerprint(session.project)):
                    raise ValueError("Sesión de reproducción vencida")
                project, root = deepcopy(session.project), session.editor.root
                clip = session.clip(key)
                base = clip.offset / 30 if clip.kind in ("video", "video_audio") else 0
                ffmpeg = session.preferences["tools"]["ffmpeg"]
            path = prepare_media(project, root, key, ffmpeg)
            with lock:
                if (token != session.editor.state["track_token"] or not session.project
                        or revision != fingerprint(session.project)):
                    raise ValueError("Sesión de reproducción vencida")
                for old in list(previews):
                    if old[0] != token:
                        del previews[old]
                previews[(token, revision, key)] = path
            return {"url": f"/api/prepared/{token}/{revision}/{key}", "base": base}
        except (ValueError, KeyError, StopIteration, OSError, RuntimeError) as exc:
            raise HTTPException(400, detail=str(exc) or "No se pudo preparar el recurso") from exc

    @app.get("/api/prepared/{token}/{revision}/{key}")
    def prepared(token: str, revision: str, key: str):
        from video_studio.editor_session import fingerprint
        with lock:
            path = previews.get((token, revision, key))
            if (token != session.editor.state["track_token"] or not session.project
                    or revision != fingerprint(session.project) or not path or not path.is_file()):
                raise HTTPException(404, detail="Recurso preparado ausente")
            return FileResponse(path)

    @app.post("/api/upload")
    async def upload(request: Request, kind: str, filename: str, scene: str = "", frame: int = 0,
                     replaceToken: str | None = None, discard: bool = False):
        data = await request.body()
        if len(data) > 1024 * 1024 * 1024:
            raise HTTPException(413, detail="Archivo demasiado grande")
        try:
            if kind == "image":
                from PIL import Image, UnidentifiedImageError
                from video_studio.image_track import MAX_IMAGE
                from video_studio.package_import import image_matches
                if len(data) > MAX_IMAGE or not image_matches(filename, data):
                    raise ValueError("Imagen incompatible o superior a 25 MiB")
                try:
                    with Image.open(BytesIO(data)) as image:
                        image.verify()
                except (OSError, ValueError, UnidentifiedImageError, SyntaxError) as exc:
                    raise ValueError("Imagen dañada") from exc
            with lock:
                e = session.editor
                probe = session.preferences["tools"]["ffprobe"]
                if kind in ("open", "images"):
                    session.require_replacement(replaceToken, discard)
                    with tempfile.TemporaryDirectory() as tmp:
                        if kind == "open":
                            path = Path(tmp) / "project.zip"
                            path.write_bytes(data)
                            e.open(path)
                        else:
                            project, root = create_from_package(data, e.workspace.path)
                            e.activate(project, root)
                elif not session.project:
                    raise ValueError("Crea o abre un proyecto primero")
                elif kind == "image" and scene:
                    s = next(s for s in session.project.scenes if s.id == scene)
                    e.import_scene(s, "image", filename, data, probe)
                elif kind == "audio" and scene:
                    s = next(s for s in session.project.scenes if s.id == scene)
                    e.import_scene(s, "audio", filename, data, probe)
                elif kind == "image":
                    e.import_image(filename, data, max(0, frame))
                elif kind in ("video", "capture_video"):
                    e.import_video(filename, data, probe, max(0, frame), capture=kind == "capture_video")
                elif kind == "music":
                    e.import_music(filename, data, probe)
                else:
                    raise ValueError("Tipo de recurso inválido")
                return current_state()
        except (ValueError, KeyError, TypeError, StopIteration, OSError, RuntimeError) as exc:
            raise HTTPException(400, detail=str(exc) or "Archivo inválido") from exc

    @app.post("/api/prompt")
    async def prompt(request: Request):
        from video_studio import content, prompt_profiles, session_video
        body = await request.json()
        try:
            if body.get("kind") == "json":
                return {"text": content.example_json()}
            if body.get("kind") == "session":
                if body.get("id") != preparation.get("id"):
                    raise ValueError("Prepara primero el vídeo original")
                policy = body.get("policy", "original")
                contract = session_video.mixed_prompt(preparation["id"], preparation["frames"], policy)
                profile = prompt_profiles.load_profiles()[body["profile"]]
                return {"text": prompt_profiles.with_instructions(profile, contract, visual_policy=policy)}
            profile = prompt_profiles.load_profiles()[body["profile"]]
            return {"text": prompt_profiles.with_instructions(profile, content.prompt())}
        except (ValueError, KeyError) as exc:
            raise HTTPException(400, detail=str(exc)) from exc

    @app.post("/api/prepare")
    async def prepare(request: Request, filename: str):
        from uuid import uuid4
        from video_studio.video_preparation import VIDEO_EXTENSIONS
        from video_studio.video_clips import inspect_video
        from video_studio.ai_package import safe_name
        data = await request.body()
        if Path(filename).suffix.lower() not in VIDEO_EXTENSIONS or not data:
            raise HTTPException(400, detail="Vídeo original inválido")
        with lock:
            folder = session.editor.workspace.path / "preparation" / uuid4().hex
            folder.mkdir(parents=True)
            original = folder / safe_name(filename)
            original.write_bytes(data)
            try:
                frames, _ = inspect_video(original, session.preferences["tools"]["ffprobe"])
            except (ValueError, OSError, RuntimeError) as exc:
                original.unlink(missing_ok=True)
                raise HTTPException(400, detail=str(exc)) from exc
            key = folder.name
            preparation.clear()
            preparation.update(id=key, original=original, frames=frames, folder=folder)
            return {"id": key, "frames": frames}

    @app.post("/api/prepare-package")
    async def prepare_package(request: Request):
        from video_studio import ai_package, session_video, video_preparation, prompt_profiles
        body = await request.json()
        with lock:
            try:
                if body.get("id") != preparation.get("id"):
                    raise ValueError("Prepara primero el vídeo original")
                tools = session.preferences["tools"]
                profile = prompt_profiles.load_profiles()[body.get("profile", session.preferences["preparation"]["session_profile"])]
                policy = body.get("policy", "original")
                prompt = prompt_profiles.with_instructions(profile, session_video.mixed_prompt(
                    preparation["id"], preparation["frames"], policy), visual_policy=policy)
                proxy = preparation["folder"] / "analysis.mp4"
                variant = body.get("variant", "bundle")
                if variant != "text" and not proxy.exists():
                    video_preparation.prepare_proxy(preparation["original"], proxy, tools["ffmpeg"], tools["ffprobe"])
                target = preparation["folder"] / (uuid4().hex + ".zip")
                if variant == "proxy":
                    return FileResponse(proxy, filename=video_preparation.proxy_filename(preparation["original"].name))
                if variant == "bundle":
                    ai_package.write_ai_bundle(target, proxy, prompt, video_name=proxy.name)
                else:
                    ai_package.write_ai_package(target, None if variant == "text" else proxy, prompt)
                return FileResponse(target, filename="VideoStudio-IA.zip")
            except (ValueError, KeyError, OSError, RuntimeError) as exc:
                raise HTTPException(400, detail=str(exc)) from exc

    @app.post("/api/import-session")
    async def import_session(request: Request, id: str, replaceToken: str | None = None, discard: bool = False):
        from video_studio.session_video import create_from_session
        data = await request.body()
        with lock:
            try:
                session.require_replacement(replaceToken, discard)
                if id != preparation.get("id"):
                    raise ValueError("Prepara primero el vídeo original")
                tools = session.preferences["tools"]
                project, root = create_from_session(data, session.editor.workspace.path, tools["ffprobe"],
                    preparation["original"], id, tools["ffmpeg"])
                session.editor.activate(project, root)
                return current_state()
            except (ValueError, KeyError, OSError, RuntimeError) as exc:
                raise HTTPException(400, detail=str(exc)) from exc

    @app.post("/api/save")
    def save():
        with lock:
            try:
                if not session.project:
                    raise ValueError("No hay proyecto")
                folder = session.editor.workspace.path / "downloads"
                folder.mkdir(exist_ok=True)
                name = project_filename(session.project.title)
                path = folder / name
                session.editor.save(path, overwrite=True)
                return FileResponse(path, filename=name, media_type="application/zip")
            except (ValueError, OSError, RuntimeError) as exc:
                raise HTTPException(400, detail=str(exc)) from exc

    @app.get("/api/progress/{job}")
    def progress_status(job: str):
        with progress_lock:
            return progress_jobs.get(job, {}).copy()

    @app.post("/api/export")
    def export(body: dict):
        job = str(body.get("job", ""))[:64]
        def progress(fraction, message):
            if job:
                with progress_lock:
                    now = time.monotonic()
                    for key in list(progress_jobs):
                        if now - progress_jobs[key]["time"] > 600:
                            del progress_jobs[key]
                    progress_jobs[job] = dict(fraction=fraction, message=message, time=now)
        progress(0, "Validando entradas")
        with lock:
            try:
                if not session.project:
                    raise ValueError("No hay proyecto")
                folder = Path(session.preferences["paths"]["exports"]).expanduser()
                folder.mkdir(parents=True, exist_ok=True)
                name = project_filename(session.project.title).removesuffix(".zip")
                path = folder / (name + ".mp4")
                index = 1
                while path.exists():
                    path = folder / f"{name}-{index}.mp4"
                    index += 1
                tools = session.preferences["tools"]
                render_timeline(session.project, session.editor.root, path, tools["ffmpeg"], tools["ffprobe"],
                                body.get("resolution", "720p"), progress=progress)
                return {"path": str(path)}
            except (ValueError, OSError, RuntimeError) as exc:
                raise HTTPException(400, detail=str(exc)) from exc

    @app.get("/")
    def index():
        return FileResponse(STATIC / "index.html")

    @app.get("/{filename}")
    def static_file(filename: str):
        allowed = {"studio.css", "studio.js", "panels.js", "bridge.js",
                   "landscape.svg", "timeline_scale.js", "subtitle_track.js"}
        if filename not in allowed:
            raise HTTPException(404)
        return FileResponse(STATIC / filename)
    return app


def main():
    from video_studio.platform_tools import refresh_tool_path
    refresh_tool_path()
    port = int(os.environ.get("VIDEO_STUDIO_PORT", "8080"))
    browser_port = None if os.environ.get("VIDEO_STUDIO_NO_BROWSER") == "1" else port
    config = uvicorn.Config(create_app(), host="127.0.0.1", port=port)
    try:
        BrowserServer(config, browser_port).run()
    except KeyboardInterrupt:
        pass
