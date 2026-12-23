"""Catálogo y descarga de pistas públicas de Pixabay."""
from functools import lru_cache
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from uuid import uuid4

from video_studio.project import asset_path
from video_studio.timeline import Clip, DEFAULT_FRAMES

LICENSE = "https://pixabay.com/service/license-summary/"
CONFIG = json.loads(Path(__file__).with_name("pixabay_music.json").read_text(encoding="utf-8"))
CATALOG = CONFIG["tracks"]
PAGE_HOSTS = {"pixabay.com", "www.pixabay.com"}
AUDIO_HOSTS = PAGE_HOSTS | {"cdn.pixabay.com"}


def validate_url(url, audio=False):
    if not isinstance(url, str):
        raise ValueError("URL de Pixabay inválida")
    url = url.strip()
    try:
        parts = urlsplit(url)
        valid = (parts.scheme == "https" and parts.hostname in (AUDIO_HOSTS if audio else PAGE_HOSTS)
                 and parts.username is None and parts.password is None and parts.port in (None, 443))
    except ValueError:
        valid = False
    if not valid or (not audio and not re.fullmatch(r"/music/[a-zA-Z0-9-]+-\d+/?", parts.path)):
        raise ValueError("Introduce una URL HTTPS de una pista de pixabay.com/music/")
    return url


class PixabayRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        validate_url(newurl, audio=True)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def open_pixabay(url, audio=False):
    url = validate_url(url, audio)
    request = Request(url, headers={"User-Agent": "Mozilla/5.0 VideoStudio/1.0"})
    return build_opener(PixabayRedirect()).open(request, timeout=30)


class AudioPage(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []
        self.script = False
        self.scripts = []
        self.title = ""
        self.in_title = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "script" and attrs.get("type") == "application/ld+json":
            self.script = True
        if tag == "title":
            self.in_title = True
        if tag in ("audio", "source") and attrs.get("src"):
            self.urls.append(attrs["src"])
        if tag == "meta" and attrs.get("property") in ("og:audio", "og:audio:url", "og:audio:secure_url"):
            self.urls.append(attrs.get("content", ""))

    def handle_endtag(self, tag):
        if tag == "script":
            self.script = False
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.script:
            self.scripts.append(data)
        if self.in_title:
            self.title += data


def audio_urls(value):
    if isinstance(value, dict):
        types = value.get("@type", [])
        if isinstance(types, str):
            types = [types]
        if "AudioObject" in types or "MusicRecording" in types:
            if isinstance(value.get("contentUrl"), str):
                yield value["contentUrl"]
        for child in value.values():
            yield from audio_urls(child)
    elif isinstance(value, list):
        for child in value:
            yield from audio_urls(child)


@lru_cache(maxsize=32)
def resolve_page(page):
    page = validate_url(page)
    with open_pixabay(page) as response:
        raw = response.read(4 * 1024 * 1024 + 1)
    if len(raw) > 4 * 1024 * 1024:
        raise ValueError("La página de Pixabay es demasiado grande")
    parser = AudioPage()
    parser.feed(raw.decode("utf-8", errors="replace"))
    candidates = []
    for script in parser.scripts:
        try:
            candidates.extend(audio_urls(json.loads(script)))
        except (ValueError, TypeError):
            continue
    for url in candidates + parser.urls:
        try:
            return validate_url(url, audio=True), parser.title.strip() or "Música de Pixabay"
        except ValueError:
            continue
    raise RuntimeError("Pixabay no publicó una URL de audio accesible para esta pista")


def catalog_item(track_id):
    if track_id not in CATALOG:
        raise ValueError("Pista desconocida")
    return CATALOG[track_id]


def track_page(track):
    return CATALOG[track]["page"] if track in CATALOG else validate_url(track)


def fetch_audio(track, destination):
    page = track_page(track)
    url, title = resolve_page(page)
    with open_pixabay(url, audio=True) as response, destination.open("wb") as output:
        remaining = 100 * 1024 * 1024
        while chunk := response.read(65536):
            remaining -= len(chunk)
            if remaining < 0:
                raise ValueError("La música supera el límite de 100 MiB")
            output.write(chunk)
    return page, CATALOG.get(track, {}).get("title", title)


def preview(track_id, ffmpeg="ffmpeg"):
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "audio"
        fetch_audio(track_id, path)
        try:
            result = subprocess.run([ffmpeg, "-v", "error", "-i", str(path), "-t", "20",
                                     "-vn", "-ac", "2", "-ar", "44100", "-f", "mp3", "pipe:1"],
                                    capture_output=True, timeout=60, check=True)
        except (OSError, subprocess.SubprocessError) as exc:
            raise RuntimeError("No se pudo preparar la muestra") from exc
        return result.stdout


def download(track_id, directory, ffprobe="ffprobe"):
    from video_studio.render import audio_duration
    relative = f"assets/music/{uuid4().hex}.mp3"
    destination = asset_path(directory, relative)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        path = Path(temp) / "audio.mp3"
        page, title = fetch_audio(track_id, path)
        audio_duration(path, ffprobe)
        path.replace(destination)
    return {"file": relative, "title": title, "source": page, "license": LICENSE}


def set_music(project, metadata):
    project.music = metadata
    if project.clips is None:
        project.clips = []
    if not any(c.kind == "music" for c in project.clips):
        end = max((c.end for c in project.clips), default=DEFAULT_FRAMES)
        project.clips.append(Clip(uuid4().hex, "", "music", 0, max(1, end)))
