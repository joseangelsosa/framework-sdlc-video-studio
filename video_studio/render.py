"""Inspección y montaje de medios mediante FFmpeg."""
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
import wave

from .project import asset_path, validate

FPS = 30
WIDTH, HEIGHT = 1920, 1080


def run(arguments, cwd=None):
    try:
        result = subprocess.run(arguments, cwd=cwd, capture_output=True, text=True, check=False)
    except OSError as exc:
        raise RuntimeError(f"No se pudo ejecutar {arguments[0]}: {exc}") from exc
    if result.returncode:
        raise RuntimeError(result.stderr.strip()[-3000:] or f"Error de {arguments[0]}")
    return result.stdout


def probe(path, ffprobe="ffprobe"):
    output = run([ffprobe, "-v", "error", "-show_streams", "-show_format",
                  "-of", "json", str(path)])
    return json.loads(output)


def audio_duration(path, ffprobe="ffprobe"):
    info = probe(path, ffprobe)
    streams = [s for s in info.get("streams", []) if s.get("codec_type") == "audio"]
    if not streams:
        raise ValueError("El archivo no contiene audio")
    for value in (streams[0].get("duration"), info.get("format", {}).get("duration")):
        try:
            duration = float(value)
        except (ValueError, TypeError):
            continue
        if math.isfinite(duration) and duration > 0:
            return duration
    raise ValueError("No se pudo determinar la duración del audio")


def validate_media(project, directory, ffprobe="ffprobe"):
    errors = validate(project, directory)
    if errors:
        return errors
    for index, scene in enumerate(project.scenes, 1):
        try:
            image = probe(asset_path(directory, scene.image), ffprobe)
            if not any(s.get("codec_type") == "video" and s.get("width", 0) > 0
                       and s.get("height", 0) > 0 for s in image.get("streams", [])):
                raise ValueError("Imagen incompatible")
            audio_duration(asset_path(directory, scene.audio), ffprobe)
        except (ValueError, RuntimeError, OSError) as exc:
            errors.append(f"Escena {index}: {exc}")
    return errors


def render(project, directory, destination, ffmpeg="ffmpeg", ffprobe="ffprobe"):
    errors = validate_media(project, directory, ffprobe)
    if errors:
        raise ValueError("\n".join(errors))
    target = Path(destination).resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    # El directorio temporal comparte sistema de archivos con el destino.
    with tempfile.TemporaryDirectory(prefix=".render-", dir=target.parent) as temp:
        work = Path(temp)
        videos, audio_files = [], []
        for index, scene in enumerate(project.scenes):
            image = asset_path(directory, scene.image)
            audio = asset_path(directory, scene.audio)
            frames = max(1, math.ceil(audio_duration(audio, ffprobe) * FPS))
            duration = frames / FPS
            video_name, audio_name = f"scene-{index}.mp4", f"scene-{index}.wav"
            filters = (f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=decrease:"
                       f"force_divisible_by=2,pad={WIDTH}:{HEIGHT}:(ow-iw)/2:(oh-ih)/2,"
                       "setsar=1,format=yuv420p")
            run([ffmpeg, "-v", "error", "-y", "-loop", "1", "-i", str(image),
                 "-vf", filters, "-r", str(FPS), "-frames:v", str(frames),
                 "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", video_name], work)
            run([ffmpeg, "-v", "error", "-y", "-i", str(audio),
                 "-af", f"apad,atrim=duration={duration:.9f},asetpts=PTS-STARTPTS",
                 "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", audio_name], work)
            videos.append(video_name)
            audio_files.append(audio_name)
        (work / "videos.txt").write_text("".join(f"file '{name}'\n" for name in videos))
        with wave.open(str(work / "audio.wav"), "wb") as output:
            output.setparams((2, 2, 48000, 0, "NONE", "not compressed"))
            for name in audio_files:
                with wave.open(str(work / name), "rb") as source:
                    while data := source.readframes(65536):
                        output.writeframesraw(data)
        run([ffmpeg, "-v", "error", "-y", "-f", "concat", "-safe", "1",
             "-i", "videos.txt", "-i", "audio.wav", "-map", "0:v:0", "-map", "1:a:0",
             "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
             "-movflags", "+faststart", "result.mp4"], work)
        (work / "result.mp4").replace(target)
    return target
