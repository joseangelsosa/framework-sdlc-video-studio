"""Preparación de copias para análisis y comprobación temporal de originales."""
from pathlib import Path

from video_studio.render import run_encoding
from video_studio.timeline import FPS
from video_studio.video_clips import inspect_video

VIDEO_EXTENSIONS = {".mp4", ".mov", ".mkv", ".webm", ".m4v"}
MAX_ORIGINAL = 8 * 1024 ** 3


def proxy_filename(original_name):
    """Conserva el nombre base del original para la descarga de la copia."""
    name = Path(original_name.replace("\\", "/")).stem
    return f"VideoStudio-Light-{name or 'video'}.mp4"


async def prepare_analysis_copy(source, destination, already_compressed, compress):
    """Reutiliza el archivo recibido cuando la persona omite la compresión."""
    if already_compressed:
        return Path(source)
    await compress(source, destination)
    return Path(destination)


def prepare_proxy(source, destination, ffmpeg="ffmpeg", ffprobe="ffprobe", progress=None):
    """Genera una copia completa con origen temporal común y conserva el audio."""
    source, destination = Path(source), Path(destination)
    if source.resolve() == destination.resolve():
        raise ValueError("El destino debe ser distinto del original")
    duration, _ = inspect_video(source, ffprobe)
    destination.parent.mkdir(parents=True, exist_ok=True)
    args = [ffmpeg, "-v", "error", "-y", "-i", str(source), "-map", "0:V:0", "-map", "0:a:0?",
            "-vf", "fps=15:start_time=0,scale=w='min(1280,iw)':h='min(720,ih)':force_original_aspect_ratio=decrease:force_divisible_by=2",
            "-c:v", "libx264", "-preset", "fast", "-crf", "28", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "64k", "-ac", "1", "-movflags", "+faststart", str(destination)]
    try:
        run_encoding(args, None, duration / FPS, progress)
    except Exception:
        destination.unlink(missing_ok=True)
        raise
    return destination


def compatible_original(proxy, original, ffprobe="ffprobe"):
    """Comprueba duración y presencia de vídeo. La identidad requiere la misma grabación."""
    proxy_frames, _ = inspect_video(proxy, ffprobe)
    original_frames, has_audio = inspect_video(original, ffprobe)
    if abs(proxy_frames - original_frames) > round(0.25 * FPS):
        raise ValueError("El original y la copia del ZIP tienen distinta duración. Usa la misma grabación sin recortes.")
    return original_frames, has_audio
