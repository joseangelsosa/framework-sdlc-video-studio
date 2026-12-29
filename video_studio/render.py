"""Inspección y montaje de medios mediante FFmpeg."""
from contextlib import nullcontext
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
import wave

from .project import asset_path, validate
from .fade_colors import ffmpeg_color, valid_color
from .operation_progress import RenderCancellation
from .timeline import FPS as TIMELINE_FPS, frames, validate_clips

FPS = 30
WIDTH, HEIGHT = 1920, 1080
RESOLUTIONS = {"720p": (1280, 720), "1024": (1024, 576), "480p": (854, 480), "360p": (640, 360)}
FADE_SECONDS = 0.5


def edge_fades(project, total):
    """Fundidos dentro del intervalo, expresados en fotogramas de salida."""
    if total < 1 or not valid_color(project.start_color) or not valid_color(project.end_color):
        raise ValueError("Configuración de fundidos inválida")
    length = min(round(FADE_SECONDS * FPS), max(1, (total - 1) // 2))
    filters = [f"fade=t=in:s=0:n={length}:color={ffmpeg_color(project.start_color)}"]
    if total > 1:
        filters.append(f"fade=t=out:s={total - length - 1}:n={length}:color={ffmpeg_color(project.end_color)}")
    return ",".join(filters)


def image_filters(width, height):
    return (f"scale={width}:{height}:force_original_aspect_ratio=decrease:force_divisible_by=2,"
            f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p")


def image_inputs(image, previous, fade_frames, width, height):
    """Construye la entrada y el filtro de disolución sin alterar la duración."""
    inputs = ["-loop", "1", "-framerate", str(FPS), "-i", str(image)]
    filters = image_filters(width, height)
    if previous is None or fade_frames <= 0:
        return inputs + ["-vf", filters]
    duration = fade_frames / FPS
    inputs += ["-loop", "1", "-framerate", str(FPS), "-i", str(previous)]
    graph = (f"[0:v]{filters}[current];[1:v]{filters}[previous];"
             f"[previous][current]blend=all_expr='A*(1-min(1,T/{duration:.9f}))+B*min(1,T/{duration:.9f})'")
    return inputs + ["-filter_complex_threads", "1", "-filter_complex", graph]


def run(arguments, cwd=None, cancellation=None):
    if cancellation is not None:
        cancellation.check()
    try:
        if cancellation is None:
            result = subprocess.run(arguments, cwd=cwd, capture_output=True, text=True, check=False)
            stdout, stderr, code = result.stdout, result.stderr, result.returncode
        else:
            with subprocess.Popen(arguments, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  text=True) as process, cancellation.track(process):
                stdout, stderr = process.communicate()
                code = process.returncode
    except OSError as exc:
        raise RuntimeError(f"No se pudo ejecutar {arguments[0]}: {exc}") from exc
    if code:
        raise RuntimeError(stderr.strip()[-3000:] or f"Error de {arguments[0]}")
    return stdout


def run_encoding(arguments, cwd, seconds, progress, cancellation=None):
    """Lee el reloj de salida de FFmpeg sin bloquear su salida de errores."""
    if progress is None:
        return run(arguments, cwd, cancellation)
    if cancellation is not None:
        cancellation.check()
    with tempfile.TemporaryFile(mode="w+t") as errors:
        try:
            with subprocess.Popen([arguments[0], "-progress", "pipe:1", "-nostats", *arguments[1:]],
                                  cwd=cwd, stdout=subprocess.PIPE, stderr=errors, text=True) as process, (
                    cancellation.track(process) if cancellation is not None else nullcontext()):
                for line in process.stdout:
                    key, _, value = line.strip().partition("=")
                    if key == "out_time_us":
                        try:
                            fraction = int(value) / (seconds * 1_000_000)
                        except ValueError:
                            continue
                        progress(max(0, min(1, fraction)))
                code = process.wait()
        except OSError as exc:
            raise RuntimeError(f"No se pudo ejecutar {arguments[0]}: {exc}") from exc
        if code:
            errors.seek(0)
            raise RuntimeError(errors.read()[-3000:] or f"Error de {arguments[0]}")


def probe(path, ffprobe="ffprobe", cancellation=None):
    output = run([ffprobe, "-v", "error", "-show_streams", "-show_format",
                  "-of", "json", str(path)], cancellation=cancellation)
    return json.loads(output)


def audio_duration(path, ffprobe="ffprobe", cancellation=None):
    info = probe(path, ffprobe, cancellation)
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


def validate_media(project, directory, ffprobe="ffprobe", cancellation=None):
    if cancellation is not None:
        cancellation.check()
    errors = validate(project, directory)
    if cancellation is not None:
        cancellation.check()
    if errors:
        return errors
    for index, scene in enumerate(project.scenes, 1):
        if cancellation is not None:
            cancellation.check()
        kinds = ({"image", "audio"} if project.clips is None else
                 {c.kind for c in project.clips if c.scene_id == scene.id})
        try:
            if "image" in kinds:
                image = probe(asset_path(directory, scene.image), ffprobe, cancellation)
                if not any(s.get("codec_type") == "video" and s.get("width", 0) > 0
                           and s.get("height", 0) > 0 for s in image.get("streams", [])):
                    raise ValueError("Imagen incompatible")
            if "video" in kinds or "video_audio" in kinds:
                from video_studio.video_clips import inspect_video
                inspect_video(asset_path(directory, scene.video), ffprobe)
            if "audio" in kinds:
                audio_duration(asset_path(directory, scene.audio), ffprobe, cancellation)
        except (ValueError, RuntimeError, OSError) as exc:
            errors.append(f"Escena {index}: {exc}")
    if project.music_enabled and project.music:
        if project.music.get("pending"):
            errors.append("Música de fondo pendiente de descargar. Reintenta desde el selector.")
        else:
            try:
                audio_duration(asset_path(directory, project.music["file"]), ffprobe, cancellation)
            except (KeyError, ValueError, RuntimeError, OSError) as exc:
                errors.append(f"Música de fondo: {exc}")
    return errors


def render(project, directory, destination, ffmpeg="ffmpeg", ffprobe="ffprobe"):
    if project.clips is not None:
        return render_timeline(project, directory, destination, ffmpeg, ffprobe)
    errors = validate_media(project, directory, ffprobe)
    if errors:
        raise ValueError("\n".join(errors))
    target = Path(destination).resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    # El directorio temporal comparte sistema de archivos con el destino.
    with tempfile.TemporaryDirectory(prefix=".render-", dir=target.parent) as temp:
        work = Path(temp)
        videos, audio_files = [], []
        total_frames = 0
        for index, scene in enumerate(project.scenes):
            image = asset_path(directory, scene.image)
            audio = asset_path(directory, scene.audio)
            frames = max(1, math.ceil(audio_duration(audio, ffprobe) * FPS))
            total_frames += frames
            duration = frames / FPS
            video_name, audio_name = f"scene-{index}.mp4", f"scene-{index}.wav"
            previous = asset_path(directory, project.scenes[index - 1].image) if index else None
            fade = min(round(FADE_SECONDS * FPS), frames // 2, previous_frames // 2) if index else 0
            run([ffmpeg, "-v", "error", "-y", *image_inputs(image, previous, fade, WIDTH, HEIGHT),
                 "-r", str(FPS), "-frames:v", str(frames),
                 "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", video_name], work)
            previous_frames = frames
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
             "-vf", edge_fades(project, total_frames), "-c:v", "libx264", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "192k", "-shortest",
             "-movflags", "+faststart", "result.mp4"], work)
        (work / "result.mp4").replace(target)
    return target


def render_timeline(project, directory, destination, ffmpeg="ffmpeg", ffprobe="ffprobe",
                    resolution="720p", preview=False, progress=None, cancellation=None):
    """Montaje de pistas independientes desde una instantánea del proyecto."""
    cancellation = cancellation or RenderCancellation()
    cancellation.check()
    validate_clips(project)
    errors = validate_media(project, directory, ffprobe, cancellation)
    cancellation.check()
    if errors:
        raise ValueError("\n".join(errors))
    if resolution not in RESOLUTIONS:
        raise ValueError("Resolución incompatible")
    if not project.clips:
        raise ValueError("La línea de tiempo está vacía")
    width, height = (480, 270) if preview else RESOLUTIONS[resolution]
    scenes = {scene.id: scene for scene in project.scenes}
    from dataclasses import replace
    from video_studio.video_range import cropped_clips, music_fade, video_range
    start, end = video_range(project)
    from video_studio.subtitles import Cue, timeline_cues, write_sequence
    captions = [Cue(max(cue.start, start) - start, min(cue.end, end) - start, cue.text)
                for cue in timeline_cues(project) if cue.start < end and cue.end > start]
    cancellation.check()
    project = replace(project, clips=cropped_clips(project.clips, start, end))
    total = end - start
    target = Path(destination).resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".render-", dir=target.parent) as temp:
        work = Path(temp)
        videos = []
        cursor = 0
        rendered_frames = 0
        def segment(scene, length, previous=None, fade=0, clip=None, previous_clip=None):
            nonlocal rendered_frames
            cancellation.check()
            name = f"part-{len(videos)}.mp4"
            args = [ffmpeg, "-v", "error", "-y"]
            if scene is None:
                args += ["-f", "lavfi", "-i", f"color=c=black:s={width}x{height}:r={FPS}"]
                args += ["-vf", image_filters(width, height)]
            elif clip and clip.kind == "video" or previous_clip and previous_clip.kind == "video" and fade:
                def source_args(item, item_clip, tail=False):
                    if item_clip.kind == "video":
                        offset = item_clip.offset
                        if tail:
                            offset += max(0, item_clip.end - item_clip.start - fade)
                        return ["-ss", f"{offset / FPS:.9f}", "-i", str(asset_path(directory, item.video))]
                    return ["-loop", "1", "-framerate", str(FPS), "-i", str(asset_path(directory, item.image))]
                args += source_args(scene, clip)
                filters = image_filters(width, height)
                if previous and fade:
                    args += source_args(previous, previous_clip, True)
                    graph = (f"[0:v]fps={FPS},{filters},tpad=stop_mode=clone:stop_duration={length / FPS:.9f}[cur];"
                             f"[1:v]fps={FPS},{filters},tpad=stop_mode=clone:stop_duration={length / FPS:.9f}[prev];"
                             f"[prev][cur]blend=all_expr='A*(1-min(1,T/{fade / FPS:.9f}))+B*min(1,T/{fade / FPS:.9f})'")
                    args += ["-filter_complex_threads", "1", "-filter_complex", graph]
                else:
                    args += ["-vf", f"fps={FPS},{filters},tpad=stop_mode=clone:stop_duration={length / FPS:.9f}"]
            else:
                args += image_inputs(asset_path(directory, scene.image),
                                     asset_path(directory, previous.image) if previous else None, fade, width, height)
            args += ["-r", str(FPS), "-frames:v", str(length), "-an", "-c:v", "libx264",
                     "-preset", "ultrafast" if preview else "medium", "-crf", "32" if preview else "20",
                     "-pix_fmt", "yuv420p", name]
            if progress:
                start = rendered_frames
                run_encoding(args, work, length / FPS,
                             lambda fraction: progress(0.05 + 0.60 * (start + length * fraction) / total,
                                                       "Montando elementos visuales"), cancellation)
            else:
                run(args, work, cancellation)
            videos.append(name)
            rendered_frames += length
        previous_clip = None
        for clip in sorted((c for c in project.clips if c.kind in ("image", "video")), key=lambda c: c.start):
            if clip.start > cursor:
                segment(None, clip.start - cursor)
            adjacent = previous_clip is not None and previous_clip.end == clip.start
            fade = min(round(FADE_SECONDS * FPS), (clip.end - clip.start) // 2,
                       (previous_clip.end - previous_clip.start) // 2) if adjacent else 0
            from video_studio.video_clips import dissolve_enabled
            if adjacent and not dissolve_enabled(project, previous_clip, clip):
                fade = 0
            segment(scenes[clip.scene_id], clip.end - clip.start,
                    scenes[previous_clip.scene_id] if adjacent else None, fade, clip, previous_clip if adjacent else None)
            cursor = clip.end
            previous_clip = clip
        if cursor < total:
            segment(None, total - cursor)
        (work / "videos.txt").write_text("".join(f"file '{name}'\n" for name in videos), encoding="utf-8")
        cursor = 0
        with wave.open(str(work / "audio.wav"), "wb") as output:
            output.setparams((2, 2, 48000, 0, "NONE", "not compressed"))
            def silence(frame_count):
                samples = frame_count * (48000 // FPS)
                while samples:
                    cancellation.check()
                    count = min(samples, 65536)
                    output.writeframesraw(b"\0" * (count * 4))
                    samples -= count
            for clip in sorted((c for c in project.clips if c.kind == "audio"), key=lambda c: c.start):
                cancellation.check()
                if progress:
                    progress(0.65 + 0.08 * clip.start / total, "Preparando narraciones")
                silence(clip.start - cursor)
                audio = asset_path(directory, scenes[clip.scene_id].audio)
                duration = (clip.end - clip.start) / FPS
                if clip.offset / FPS >= audio_duration(audio, ffprobe, cancellation):
                    silence(clip.end - clip.start)
                    cursor = clip.end
                    continue
                run([ffmpeg, "-v", "error", "-y", "-ss", f"{clip.offset / FPS:.9f}", "-i", str(audio),
                     "-af", f"apad,atrim=duration={duration:.9f},asetpts=PTS-STARTPTS", "-ar", "48000",
                     "-ac", "2", "-c:a", "pcm_s16le", "part.wav"], work, cancellation)
                with wave.open(str(work / "part.wav"), "rb") as source:
                    while data := source.readframes(65536):
                        cancellation.check()
                        output.writeframesraw(data)
                cursor = clip.end
            silence(total - cursor)
        args = [ffmpeg, "-v", "error", "-y", "-f", "concat", "-safe", "1", "-i", "videos.txt",
                "-i", "audio.wav"]
        music = [c for c in project.clips if c.kind == "music"] if project.music_enabled else []
        video_audio = [c for c in project.clips if c.kind == "video_audio"
                       and scenes[c.scene_id].video_has_audio and project.video_enabled
                       and project.video_audio_controls.get(c.id, {}).get("enabled", True)]
        graph = f"[1:a]volume={project.voice_volume:.6f}[voice]"
        channels = ["[voice]"]
        for index, clip in enumerate(music + video_audio, 2):
            is_music = clip.kind == "music"
            if is_music:
                args += ["-stream_loop", "-1", "-i", str(asset_path(directory, project.music["file"]))]
                volume = project.music_volume
            else:
                args += ["-i", str(asset_path(directory, scenes[clip.scene_id].video))]
                volume = project.video_volume * project.video_audio_controls.get(clip.id, {}).get("volume", 1.0)
            duration = (clip.end - clip.start) / FPS
            fade = music_fade(duration, clip.start / FPS, total / FPS) if is_music else ""
            label = f"extra{index}"
            graph += (f";[{index}:a:0]aresample=48000,atrim=start={clip.offset / FPS:.9f}:duration={duration:.9f},"
                      f"asetpts=PTS-STARTPTS,volume={volume:.6f}{fade},"
                      f"adelay={clip.start * (48000 // FPS)}S:all=1[{label}]")
            channels.append(f"[{label}]")
        if len(channels) > 1:
            graph += (";" + "".join(channels) + f"amix=inputs={len(channels)}:duration=first:normalize=0,"
                      "alimiter=limit=0.98:level=0:latency=1[mix]")
        else:
            graph += ";[voice]anull[mix]"
        graph += f";[mix]apad,atrim=end_sample={total * (48000 // FPS)}[output]"
        video_map = "0:v:0"
        video_filters = ["-vf", edge_fades(project, total)]
        if captions:
            if progress:
                progress(0.73, "Preparando subtítulos")
            write_sequence(captions, total, width, height, project.subtitle_size, work,
                           project.subtitle_color, project.subtitle_opacity, cancellation)
            index = 2 + len(music) + len(video_audio)
            args += ["-f", "concat", "-safe", "0", "-i", "subtitles.txt"]
            graph += (f";[0:v]{edge_fades(project, total)}[base];"
                      f"[{index}:v]fps={FPS},format=rgba[subs];"
                      "[base][subs]overlay=0:0:eof_action=pass[video]")
            video_map = "[video]"
            video_filters = []
        final_args = [*args, "-filter_complex_threads", "1", "-filter_complex", graph, "-map", video_map,
             "-map", "[output]", *video_filters, "-c:v", "libx264", "-pix_fmt", "yuv420p",
             "-preset", "ultrafast" if preview else "medium", "-crf", "32" if preview else "20", "-c:a", "aac",
             "-b:a", "96k" if preview else "192k", "-t", f"{total / FPS:.9f}",
             "-movflags", "+faststart", "result.mp4"]
        run_encoding(final_args, work, total / FPS,
                     (lambda fraction: progress(0.75 + 0.24 * fraction, "Codificando vídeo")) if progress else None,
                     cancellation)
        cancellation.publish(work / "result.mp4", target)
    return target
