"""Fotogramas iniciales de fragmentos en la carpeta temporal del proyecto."""
from functools import lru_cache
import hashlib
from pathlib import Path
import subprocess
from threading import BoundedSemaphore
from uuid import uuid4

_EXTRACTION_SLOTS = BoundedSemaphore(2)


@lru_cache(maxsize=1024)
def _extract(source, stamp, offset, ffmpeg, destination):
    target = Path(destination)
    if target.is_file() and target.stat().st_size:
        return target
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_name(uuid4().hex + ".png")
    try:
        with _EXTRACTION_SLOTS:
            if target.is_file() and target.stat().st_size:
                return target
            subprocess.run([ffmpeg, "-v", "error", "-y", "-ss", f"{offset / 30:.9f}", "-i", source,
                            "-frames:v", "1", "-vf", "scale=240:-2", str(temporary)],
                           capture_output=True, check=True, timeout=15)
            if temporary.is_file() and temporary.stat().st_size:
                temporary.replace(target)
                return target
    except (OSError, subprocess.SubprocessError):
        pass
    finally:
        temporary.unlink(missing_ok=True)
    return None



def video_thumbnail(root, reference, offset, ffmpeg):
    from video_studio.project import asset_path
    source = asset_path(root, reference)
    try:
        stat = source.stat()
    except OSError:
        return None
    stamp = (stat.st_mtime_ns, stat.st_size)
    key = hashlib.sha256(repr((str(source), stamp, offset)).encode()).hexdigest()
    return _extract(str(source), stamp, offset, ffmpeg, str(Path(root) / ".thumbnails" / (key + ".png")))


def image_thumbnail(root, reference):
    """Reduce imágenes para las pistas y conserva una copia por versión."""
    from PIL import Image, ImageOps
    from video_studio.project import asset_path
    source = asset_path(root, reference)
    try:
        stat = source.stat()
        key = hashlib.sha256(repr((str(source), stat.st_mtime_ns, stat.st_size, "image-v1")).encode()).hexdigest()
        target = Path(root) / ".thumbnails" / (key + ".png")
        if target.is_file() and target.stat().st_size:
            return target
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary = target.with_name(uuid4().hex + ".png")
        try:
            with Image.open(source) as image:
                image.thumbnail((320, 180))
                image = ImageOps.exif_transpose(image)
                image.convert("RGBA").save(temporary, format="PNG")
            temporary.replace(target)
        finally:
            temporary.unlink(missing_ok=True)
        return target
    except (OSError, ValueError, Image.DecompressionBombError):
        return None
