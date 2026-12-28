"""Plan de reproducción del montaje en fotogramas, independiente del visor."""
from dataclasses import asdict
import hashlib
from pathlib import Path
from threading import Lock
from uuid import uuid4

from video_studio.project import asset_path
from video_studio.render import FADE_SECONDS
from video_studio.subtitles import timeline_cues
from video_studio.timeline import FPS, subtitle_clips
from video_studio.video_clips import dissolve_enabled

_PREVIEW_LOCKS = tuple(Lock() for _ in range(32))


def playback_end(project):
    """Incluye las posiciones ocupadas del montaje y los subtítulos desplazados."""
    clips = [*(project.clips or []), *(subtitle_clips(project) if project.subtitles_enabled else [])]
    return max((clip.end for clip in clips), default=0)


def playback_plan(project, directory, url_for, token, revision):
    """Resuelve recursos, recortes y ganancias sin aplicar ajustes de exportación."""
    scenes = {scene.id: scene for scene in project.scenes}
    clips = project.clips or []
    clips_by_id = {clip.id: clip for clip in clips}
    resources = {}
    visual, audio = [], []

    def resource(reference):
        if not reference:
            return None
        if reference in resources:
            return resources[reference]
        try:
            path = asset_path(directory, reference)
            if not path.is_file():
                return None
            stat = path.stat()
            resources[reference] = f"{url_for(str(path))}?v={stat.st_mtime_ns}-{stat.st_size}"
            return resources[reference]
        except (ValueError, OSError):
            return None

    for clip in sorted(clips, key=lambda c: (c.start, c.id)):
        scene = scenes.get(clip.scene_id)
        item = {"id": clip.id, "start": clip.start, "end": clip.end, "offset": clip.offset}
        if clip.kind in ("image", "video"):
            item.update(kind=clip.kind, url=resource(getattr(scene, clip.kind, "")), fade=0)
            if visual:
                previous = visual[-1]
                previous_clip = clips_by_id[previous["id"]]
                if previous["end"] == clip.start and dissolve_enabled(project, previous_clip, clip):
                    item["fade"] = min(round(FADE_SECONDS * FPS), (clip.end - clip.start) // 2,
                                       (previous["end"] - previous["start"]) // 2)
            visual.append(item)
        elif clip.kind == "audio":
            item.update(kind="audio", url=resource(scene.audio), volume=project.voice_volume)
            audio.append(item)
        elif clip.kind == "music" and project.music_enabled:
            item.update(kind="music", url=resource(project.music.get("file")), volume=project.music_volume)
            audio.append(item)
        elif clip.kind == "video_audio" and scene and scene.video_has_audio and project.video_enabled:
            controls = project.video_audio_controls.get(clip.id, {})
            if controls.get("enabled", True):
                item.update(kind="video_audio", url=resource(scene.video),
                            volume=project.video_volume * controls.get("volume", 1))
                audio.append(item)
    return {"token": token, "revision": revision, "fps": FPS,
            "end": playback_end(project), "frame": project.playhead_frame,
            "visual": visual, "audio": audio, "cues": [asdict(c) for c in timeline_cues(project)],
            "subtitle": {"size": project.subtitle_size, "color": project.subtitle_color,
                         "opacity": project.subtitle_opacity}}


def prepare_media(project, directory, clip_id, ffmpeg):
    """Prepara una copia ligera para medios incompatibles o de alta resolución."""
    from video_studio.render import run

    clip = next((c for c in project.clips or [] if c.id == clip_id), None)
    if clip is None or clip.kind not in ("video", "audio", "video_audio", "music"):
        raise ValueError("Recurso de reproducción desconocido")
    scene = next((s for s in project.scenes if s.id == clip.scene_id), None)
    ref = (project.music.get("file") if clip.kind == "music" else
           getattr(scene, "audio" if clip.kind == "audio" else "video", ""))
    if not ref:
        raise ValueError("Recurso de reproducción ausente")
    source = asset_path(directory, ref)
    stat = source.stat()
    segment = (clip.offset, clip.end - clip.start) if clip.kind in ("video", "video_audio") else None
    key = hashlib.sha256(f"preview-v4:{source}:{stat.st_mtime_ns}:{stat.st_size}:{clip.kind}:{segment}".encode()).hexdigest()
    folder = Path(directory) / "preview-media"
    folder.mkdir(exist_ok=True)
    suffix = ".mp4" if clip.kind == "video" else ".wav" if clip.kind == "video_audio" else ".m4a"
    target = folder / (key + suffix)
    with _PREVIEW_LOCKS[int(key[:8], 16) % len(_PREVIEW_LOCKS)]:
        if target.is_file():
            return target
        temporary = folder / (uuid4().hex + target.suffix)
        try:
            if clip.kind == "video_audio":
                # Extraer solo el intervalo usado evita decodificar toda la grabación en el navegador.
                offset, length = segment
                args = [ffmpeg, "-v", "error", "-y", "-ss", str(offset / FPS), "-i", str(source),
                        "-t", str(length / FPS), "-map", "0:a:0", "-vn",
                        "-ac", "2", "-ar", "48000", "-c:a", "pcm_s16le", str(temporary)]
            elif clip.kind == "video":
                offset, length = segment
                args = [ffmpeg, "-v", "error", "-y", "-ss", str(offset / FPS), "-i", str(source),
                        "-t", str(length / FPS), "-map", "0:V:0", "-an", "-vf",
                        "scale=w='min(960,iw)':h='min(540,ih)':force_original_aspect_ratio=decrease:force_divisible_by=2",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "ultrafast", "-crf", "28",
                        "-threads", "2", "-movflags", "+faststart", str(temporary)]
            else:
                args = [ffmpeg, "-v", "error", "-y", "-i", str(source), "-vn", "-c:a", "aac",
                        "-movflags", "+faststart", str(temporary)]
            run(args)
            temporary.replace(target)
        finally:
            temporary.unlink(missing_ok=True)
    return target
