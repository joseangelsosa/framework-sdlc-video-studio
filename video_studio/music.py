"""Catálogo de música de Pixabay y descarga del audio elegido."""
from functools import lru_cache
from pathlib import Path
import subprocess
import tempfile
from urllib.request import Request, urlopen
from uuid import uuid4

from video_studio.project import asset_path
from video_studio.timeline import Clip, DEFAULT_FRAMES

LICENSE = "https://pixabay.com/service/license-summary/"
CATALOG = {
    "calm": {
        "title": "Calm - Calm Music", "author": "andriig",
        "page": "https://pixabay.com/music/acoustic-group-calm-calm-music-632887/",
        "url": "https://cdn.pixabay.com/download/audio/2026/11/06/audio_2339a294b7.mp3?filename=andriig-calm-calm-music-632887.mp3",
    },
    "folk": {
        "title": "No Copyright Music", "author": "andriig",
        "page": "https://pixabay.com/music/folk-no-copyright-music-653759/",
        "url": "https://cdn.pixabay.com/download/audio/2026/12/17/audio_28dfcca8d5.mp3?filename=andriig-no-copyright-music-653759.mp3",
    },
    "ambient": {
        "title": "Background Music", "author": "NastelBom",
        "page": "https://pixabay.com/music/ambient-background-music-606712/",
        "url": "https://cdn.pixabay.com/download/audio/2026/09/19/audio_3acc208b3a.mp3?filename=nastelbom-background-music-606712.mp3",
    },
    "piano": {
        "title": "Piano - Background Music", "author": "No-Copyright-Music-2026",
        "page": "https://pixabay.com/music/modern-classical-piano-background-music-611657/",
        "url": "https://cdn.pixabay.com/download/audio/2026/09/28/audio_4e6c5247d3.mp3?filename=no-copyright-music-2026-piano-background-music-611657.mp3",
    },
}


def catalog_item(track_id):
    if track_id not in CATALOG:
        raise ValueError("Pista desconocida")
    return CATALOG[track_id]


@lru_cache(maxsize=8)
def preview(track_id, ffmpeg="ffmpeg"):
    """Devuelve únicamente los primeros 20 segundos."""
    item = catalog_item(track_id)
    try:
        result = subprocess.run([ffmpeg, "-v", "error", "-i", item["url"], "-t", "20",
                                 "-vn", "-ac", "2", "-ar", "44100", "-f", "mp3", "pipe:1"],
                                capture_output=True, timeout=60, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise RuntimeError(f"No se pudo preparar la muestra: {exc}") from exc
    if result.returncode or not result.stdout:
        raise RuntimeError("No se pudo obtener la muestra de Pixabay")
    return result.stdout


def download(track_id, directory, ffprobe="ffprobe"):
    """Guarda el original elegido dentro del proyecto tras validar su audio."""
    from video_studio.render import audio_duration
    item = catalog_item(track_id)
    relative = f"assets/music/{uuid4().hex}.mp3"
    destination = asset_path(directory, relative)
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=destination.parent, suffix=".mp3", delete=False) as output:
            temporary = Path(output.name)
            request = Request(item["url"], headers={"User-Agent": "VideoStudio/1.0"})
            with urlopen(request, timeout=30) as response:
                remaining = 100 * 1024 * 1024
                while chunk := response.read(65536):
                    remaining -= len(chunk)
                    if remaining < 0:
                        raise ValueError("La música supera el límite de 100 MiB")
                    output.write(chunk)
        audio_duration(temporary, ffprobe)
        temporary.replace(destination)
        return {"file": relative, "title": item["title"], "author": item["author"],
                "source": item["page"], "license": LICENSE}
    finally:
        if temporary:
            temporary.unlink(missing_ok=True)


def set_music(project, metadata):
    project.music = metadata
    if project.clips is None:
        project.clips = []
    if not any(c.kind == "music" for c in project.clips):
        end = max((c.end for c in project.clips), default=DEFAULT_FRAMES)
        project.clips.append(Clip(uuid4().hex, "", "music", 0, max(1, end)))
