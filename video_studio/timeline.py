"""Tiempos de la línea de tiempo expresados en fotogramas a 30 fps."""
from dataclasses import dataclass
import math
from uuid import uuid4

FPS = 30
DEFAULT_FRAMES = 5 * FPS


@dataclass
class Clip:
    id: str
    scene_id: str
    kind: str
    start: int
    end: int
    offset: int = 0
    automatic: bool = True


def frames(seconds):
    if not math.isfinite(seconds) or seconds <= 0:
        raise ValueError("Duración inválida")
    return max(1, math.ceil(seconds * FPS - 1e-8))


def validate_clips(project):
    if project.clips is None:
        return
    scenes = {scene.id for scene in project.scenes}
    ids = set()
    tracks = {"image": [], "audio": [], "music": []}
    for clip in project.clips:
        valid_owner = (clip.scene_id == "" and bool(project.music.get("file"))) if clip.kind == "music" else clip.scene_id in scenes
        if (not clip.id or clip.id in ids or not valid_owner or clip.kind not in tracks
                or any(type(value) is not int for value in (clip.start, clip.end, clip.offset))
                or clip.start < 0 or clip.end <= clip.start or clip.offset < 0):
            raise ValueError("Elemento temporal inválido")
        ids.add(clip.id)
        tracks[clip.kind].append(clip)
    if len(tracks["music"]) > 1:
        raise ValueError("Solo se admite una pista de música de fondo")
    for track in tracks.values():
        ordered = sorted(track, key=lambda clip: clip.start)
        if any(left.end > right.start for left, right in zip(ordered, ordered[1:])):
            raise ValueError("Los elementos de una pista no pueden solaparse")


def append_scene(project, scene, duration=DEFAULT_FRAMES):
    if project.clips is None:
        project.clips = []
    start = max((clip.end for clip in project.clips if clip.kind != "music"), default=0)
    for kind in ("image", "audio"):
        project.clips.append(Clip(uuid4().hex, scene.id, kind, start, start + duration))
    sync_music_extent(project)


def sync_music_extent(project):
    """La música automática acompaña la duración del montaje."""
    end = max((c.end for c in project.clips or [] if c.kind != "music"), default=0)
    for clip in project.clips or []:
        if clip.kind == "music" and clip.automatic and end:
            clip.end = end


def linked_clip_ids(project, clip_ids):
    """Añade los compañeros de imagen y voz cuando su enlace está activo."""
    ids = set(clip_ids)
    linked = {scene.id for scene in project.scenes if scene.linked}
    scenes = {c.scene_id for c in project.clips or [] if c.id in ids and c.kind in ("image", "audio")}
    ids.update(c.id for c in project.clips or []
               if c.scene_id in scenes & linked and c.kind in ("image", "audio"))
    return ids


def initialize(project, directory, ffprobe="ffprobe"):
    """Convierte escenas antiguas sin modificar archivos del proyecto."""
    if project.clips is not None:
        return
    from video_studio.project import asset_path
    from video_studio.render import audio_duration
    project.clips = []
    for scene in project.scenes:
        duration = DEFAULT_FRAMES
        if scene.audio:
            try:
                duration = frames(audio_duration(asset_path(directory, scene.audio), ffprobe))
            except (OSError, ValueError, RuntimeError):
                pass
        append_scene(project, scene, duration)
    project.version = 2


def edit_clip(project, clip_id, start, end, offset):
    clip = next((item for item in project.clips or [] if item.id == clip_id), None)
    if clip is None:
        raise ValueError("Elemento temporal desconocido")
    previous = clip.start, clip.end, clip.offset, clip.automatic
    clip.start, clip.end, clip.offset, clip.automatic = start, end, offset, False
    try:
        validate_clips(project)
    except ValueError:
        clip.start, clip.end, clip.offset, clip.automatic = previous
        raise
    sync_music_extent(project)


def move_clips(project, clip_ids, delta):
    """Desplaza la selección completa o conserva todos los tiempos anteriores."""
    if type(delta) is not int or not isinstance(clip_ids, list) or not clip_ids:
        raise ValueError("Movimiento inválido")
    ids = set(clip_ids)
    if any(not isinstance(i, str) for i in ids):
        raise ValueError("Identificador inválido")
    if len([c for c in project.clips or [] if c.id in ids]) != len(ids):
        raise ValueError("Elemento temporal desconocido")
    ids = linked_clip_ids(project, ids)
    clips = [clip for clip in project.clips or [] if clip.id in ids]
    if len(clips) != len(ids):
        raise ValueError("Elemento temporal desconocido")
    previous = [(clip.start, clip.end, clip.automatic) for clip in clips]
    for clip in clips:
        clip.start += delta
        clip.end += delta
        clip.automatic = False
    try:
        validate_clips(project)
    except ValueError:
        for clip, values in zip(clips, previous):
            clip.start, clip.end, clip.automatic = values
        raise
    sync_music_extent(project)


def resize_automatic(project, scene_id, duration):
    """Reorganiza las escenas iniciales solo si ninguna fue editada manualmente."""
    if project.clips is None or any(not clip.automatic for clip in project.clips if clip.kind != "music"):
        return False
    lengths = {scene.id: max((c.end - c.start for c in project.clips if c.scene_id == scene.id and c.kind != "music"),
                             default=DEFAULT_FRAMES) for scene in project.scenes}
    lengths[scene_id] = duration
    start = 0
    for scene in project.scenes:
        for clip in project.clips:
            if clip.scene_id == scene.id:
                clip.start, clip.end, clip.offset = start, start + lengths[scene.id], 0
        start += lengths[scene.id]
    sync_music_extent(project)
    return True
