"""Recursos visuales declarados por la IA y capturas locales del original."""
from pathlib import Path, PureWindowsPath
from uuid import uuid4

from video_studio.render import run
from video_studio.timeline import FPS

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}


def visual_reference(segment, source_frames):
    visual = segment.get("visual")
    if not isinstance(visual, dict) or visual.get("kind") not in ("video", "capture", "image"):
        raise ValueError("Recurso visual inválido")
    kind = visual["kind"]
    if kind == "capture":
        at = visual.get("at_seconds")
        if type(at) not in (int, float) or not 0 <= at < source_frames / FPS:
            raise ValueError("La captura está fuera del vídeo original")
    elif kind == "image":
        name = visual.get("image")
        if (not isinstance(name, str) or not name or Path(name).name != name or "\\" in name
                or PureWindowsPath(name).drive or Path(name).suffix.lower() not in IMAGE_EXTENSIONS):
            raise ValueError("Nombre de imagen inválido")
    return visual


def capture_frame(source, directory, seconds, ffmpeg="ffmpeg"):
    """Extrae una imagen del original sin modificarlo."""
    ref = "assets/" + uuid4().hex + ".png"
    target = Path(directory) / ref
    run([ffmpeg, "-v", "error", "-y", "-ss", f"{seconds:.9f}", "-i", str(source),
         "-map", "0:V:0", "-frames:v", "1", "-threads", "1", str(target)])
    if not target.is_file() or not target.stat().st_size:
        raise ValueError("No se pudo extraer la captura solicitada")
    return ref
