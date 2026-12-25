"""Fotogramas iniciales de fragmentos en la carpeta temporal del proyecto."""
from functools import lru_cache
import hashlib
from pathlib import Path
import subprocess


@lru_cache(maxsize=1024)
def _extract(source, stamp, offset, ffmpeg, destination):
    target = Path(destination)
    if target.is_file() and target.stat().st_size:
        return target
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        subprocess.run([ffmpeg, "-v", "error", "-y", "-ss", f"{offset / 30:.9f}", "-i", source,
                        "-frames:v", "1", "-vf", "scale=240:-2", str(target)],
                       capture_output=True, check=True, timeout=15)
        if target.is_file() and target.stat().st_size:
            return target
    except (OSError, subprocess.SubprocessError):
        pass
    target.unlink(missing_ok=True)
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
