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
    tracks = {"image": [], "audio": []}
    for clip in project.clips:
        if (not clip.id or clip.id in ids or clip.scene_id not in scenes or clip.kind not in tracks
                or any(type(value) is not int for value in (clip.start, clip.end, clip.offset))
                or clip.start < 0 or clip.end <= clip.start or clip.offset < 0):
            raise ValueError("Elemento temporal inválido")
        ids.add(clip.id)
        tracks[clip.kind].append(clip)
    for track in tracks.values():
        ordered = sorted(track, key=lambda clip: clip.start)
        if any(left.end > right.start for left, right in zip(ordered, ordered[1:])):
            raise ValueError("Los elementos de una pista no pueden solaparse")


def append_scene(project, scene, duration=DEFAULT_FRAMES):
    if project.clips is None:
        project.clips = []
    start = max((clip.end for clip in project.clips), default=0)
    for kind in ("image", "audio"):
        project.clips.append(Clip(uuid4().hex, scene.id, kind, start, start + duration))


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


def resize_automatic(project, scene_id, duration):
    """Reorganiza las escenas iniciales solo si ninguna fue editada manualmente."""
    if project.clips is None or any(not clip.automatic for clip in project.clips):
        return False
    lengths = {scene.id: max((c.end - c.start for c in project.clips if c.scene_id == scene.id),
                             default=DEFAULT_FRAMES) for scene in project.scenes}
    lengths[scene_id] = duration
    start = 0
    for scene in project.scenes:
        for clip in project.clips:
            if clip.scene_id == scene.id:
                clip.start, clip.end, clip.offset = start, start + lengths[scene.id], 0
        start += lengths[scene.id]
    return True
