"""Plan de reproducción del montaje en fotogramas, independiente del visor."""
from dataclasses import asdict
from pathlib import Path

from video_studio.project import asset_path
from video_studio.render import FADE_SECONDS
from video_studio.subtitles import timeline_cues
from video_studio.timeline import FPS, subtitle_clips
from video_studio.video_clips import dissolve_enabled


def playback_end(project):
    """Incluye las posiciones ocupadas del montaje y los subtítulos desplazados."""
    clips = [*(project.clips or []), *(subtitle_clips(project) if project.subtitles_enabled else [])]
    return max((clip.end for clip in clips), default=0)


def playback_plan(project, directory, url_for, token, revision):
    """Resuelve recursos, recortes y ganancias sin aplicar ajustes de exportación."""
    scenes = {scene.id: scene for scene in project.scenes}
    clips = project.clips or []
    visual, audio = [], []

    def resource(reference):
        if not reference:
            return None
        try:
            path = asset_path(directory, reference)
            return url_for(str(path)) if path.is_file() else None
        except (ValueError, OSError):
            return None

    for clip in sorted(clips, key=lambda c: (c.start, c.id)):
        scene = scenes.get(clip.scene_id)
        item = {"id": clip.id, "start": clip.start, "end": clip.end, "offset": clip.offset}
        if clip.kind in ("image", "video"):
            item.update(kind=clip.kind, url=resource(getattr(scene, clip.kind, "")), fade=0)
            if visual:
                previous = visual[-1]
                previous_clip = next(c for c in clips if c.id == previous["id"])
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
    """Convierte únicamente el recurso que el navegador no puede decodificar."""
    import hashlib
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
    key = hashlib.sha256(f"{source}:{stat.st_mtime_ns}:{stat.st_size}:{clip.kind == 'video'}".encode()).hexdigest()
    folder = Path(directory) / "preview-media"
    folder.mkdir(exist_ok=True)
    target = folder / (key + (".mp4" if clip.kind == "video" else ".m4a"))
    if target.is_file():
        return target
    from uuid import uuid4
    temporary = folder / (uuid4().hex + target.suffix)
    try:
        options = (["-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "ultrafast"]
                   if clip.kind == "video" else ["-vn", "-c:a", "aac"])
        run([ffmpeg, "-v", "error", "-y", "-i", str(source), *options, "-movflags", "+faststart", str(temporary)])
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)
    return target
