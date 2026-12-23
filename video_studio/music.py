"""Catálogo de enlaces e importación local de música de fondo."""
import json
from pathlib import Path
import re
import tempfile
from urllib.parse import urlsplit
from uuid import uuid4

from video_studio.project import asset_path
from video_studio.timeline import Clip, DEFAULT_FRAMES

LICENSE = "https://pixabay.com/service/license-summary/"
CONFIG = json.loads(Path(__file__).with_name("pixabay_music.json").read_text(encoding="utf-8"))
CATALOG = CONFIG["tracks"]
DEFAULT_TRACK = "642002"
DEFAULT_FILE = Path(__file__).resolve().parent.parent / "media" / "viacheslavstarostin-background-music-642002.mp3"
AUDIO_EXTENSIONS = {".mp3", ".wav", ".m4a", ".flac", ".ogg"}
MAX_AUDIO = 100 * 1024 * 1024


def validate_url(url):
    parts = urlsplit(url)
    if (parts.scheme != "https" or parts.netloc not in {"pixabay.com", "www.pixabay.com"}
            or not re.fullmatch(r"/music/[a-zA-Z0-9-]+-\d+/?", parts.path)):
        raise ValueError("Enlace de Pixabay inválido")
    return url


def track_page(track):
    return validate_url(CATALOG[track]["page"])


def set_music(project, metadata):
    project.music = metadata
    if project.clips is None:
        project.clips = []
    if not any(c.kind == "music" for c in project.clips):
        end = max((c.end for c in project.clips), default=DEFAULT_FRAMES)
        project.clips.append(Clip(uuid4().hex, "", "music", 0, max(1, end)))


def store_audio(directory, filename, content, ffprobe="ffprobe"):
    """Valida el audio antes de incorporarlo al proyecto."""
    from video_studio.render import audio_duration

    suffix = Path(filename).suffix.lower()
    if suffix not in AUDIO_EXTENSIONS or not content or len(content) > MAX_AUDIO:
        raise ValueError("Selecciona un audio compatible de hasta 100 MiB")
    relative = f"assets/music/{uuid4().hex}{suffix}"
    destination = asset_path(directory, relative)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        path = Path(temp) / ("audio" + suffix)
        path.write_bytes(content)
        audio_duration(path, ffprobe)
        path.replace(destination)
    stem = Path(filename).stem
    metadata = {"file": relative, "title": stem}
    track = next((key for key in CATALOG if stem.endswith("-" + key)), None)
    if track:
        metadata.update(title=CATALOG[track]["title"], source=track_page(track), license=LICENSE)
    return metadata


def prepare_default(project, directory, ffprobe="ffprobe"):
    """Copia el recurso inicial, conservando las elecciones existentes."""
    item = CATALOG[DEFAULT_TRACK]
    pending_default = project.music.get("pending") is True and project.music.get("source") == item["page"]
    if project.music and not pending_default:
        return
    metadata = store_audio(directory, DEFAULT_FILE.name, DEFAULT_FILE.read_bytes(), ffprobe)
    metadata.update(title=item["title"], source=item["page"], license=LICENSE)
    set_music(project, metadata)
