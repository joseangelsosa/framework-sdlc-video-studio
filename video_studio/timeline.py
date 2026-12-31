"""Tiempos de la línea de tiempo expresados en fotogramas a 30 fps."""
from dataclasses import dataclass, replace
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
    subtitle_linked: bool = True
    subtitle_shift: int = 0
    subtitle_removed: bool = False


def subtitle_clips(project):
    """Grupos editables derivados de la voz, con su mismo recorte de origen."""
    return [replace(voice, id="subtitle:" + voice.id, kind="subtitle",
                    start=voice.start + voice.subtitle_shift, end=voice.end + voice.subtitle_shift)
            for voice in project.clips or [] if voice.kind == "audio" and not voice.subtitle_removed]


def editor_clips(project):
    return [*(project.clips or []), *subtitle_clips(project)]


def live_scene_ids(project, kind=None):
    """Identificadores de bloques con elementos presentes en el montaje."""
    if project.clips is None:
        # Los proyectos antiguos aún no tienen clips inicializados.
        return {scene.id for scene in project.scenes
                if kind != "audio" or not scene.visual_only}
    return {clip.scene_id for clip in editor_clips(project)
            if clip.scene_id and (kind is None or clip.kind == kind)}


def frames(seconds):
    if not math.isfinite(seconds) or seconds <= 0:
        raise ValueError("Duración inválida")
    return max(1, math.ceil(seconds * FPS - 1e-8))


def validate_clips(project):
    if project.clips is None:
        return
    scenes = {scene.id for scene in project.scenes}
    visual_only = {scene.id for scene in project.scenes if scene.visual_only}
    ids = set()
    tracks = {"visual": [], "audio": [], "music": [], "video_audio": []}
    for clip in project.clips:
        valid_owner = (clip.scene_id == "" and bool(project.music.get("file") or project.music.get("pending") is True)) if clip.kind == "music" else clip.scene_id in scenes
        if (not isinstance(clip.id, str) or not clip.id or clip.id in ids or not valid_owner or clip.kind not in ("image", "video", "audio", "video_audio", "music")
                or (clip.scene_id in visual_only and clip.kind not in ("image", "video", "video_audio"))
                or any(type(value) is not int for value in (clip.start, clip.end, clip.offset, clip.subtitle_shift))
                or type(clip.subtitle_linked) is not bool or type(clip.subtitle_removed) is not bool
                or clip.start < 0 or clip.end <= clip.start or clip.offset < 0):
            raise ValueError("Elemento temporal inválido")
        ids.add(clip.id)
        tracks["visual" if clip.kind in ("image", "video") else clip.kind].append(clip)
    tracks["subtitle"] = subtitle_clips(project)
    for clip in tracks["subtitle"]:
        if clip.start < 0 or clip.id in ids:
            raise ValueError("Posición de subtítulos inválida")
    for track in tracks.values():
        ordered = sorted(track, key=lambda clip: clip.start)
        if any(left.end > right.start for left, right in zip(ordered, ordered[1:])):
            raise ValueError("Los elementos de una pista no pueden solaparse")
    if any(scene.subtitle_extensions or scene.subtitle_positions for scene in project.scenes):
        from video_studio.subtitles import validate_display
        validate_display(project)


def append_scene(project, scene, duration=DEFAULT_FRAMES):
    from video_studio.ripple import neighboring_blocks
    if project.clips is None:
        project.clips = []
    start = max((clip.end for clip in editor_clips(project) if clip.kind != "music"), default=0)
    if scene.visual_only:
        project.clips.append(Clip(uuid4().hex, scene.id, "image", start, start + duration))
        sync_music_extent(project)
        return
    for kind in ("image", "audio"):
        project.clips.append(Clip(uuid4().hex, scene.id, kind, start, start + duration))
    for left, right in neighboring_blocks(project):
        if right == scene.id:
            spans = {c.scene_id: [] for c in project.clips if c.kind in ("image", "audio")}
            for c in project.clips:
                if c.kind in ("image", "audio"):
                    spans[c.scene_id].append(c)
            if max(c.end for c in spans[left]) == min(c.start for c in spans[right]):
                project.block_links.append([left, right])
    sync_music_extent(project)


def sync_music_extent(project):
    """La música automática acompaña la duración del montaje."""
    end = max((c.end for c in project.clips or [] if c.kind != "music"), default=0)
    for clip in project.clips or []:
        if clip.kind == "music" and clip.automatic and end:
            clip.end = end


def linked_clip_ids(project, clip_ids):
    """Añade los compañeros conectados entre las pistas del mismo bloque."""
    from video_studio.ripple import groups_for
    groups = groups_for(project, include_block_links=False)
    selected = {groups[key] for key in clip_ids if key in groups}
    return {key for key, group in groups.items() if group in selected} | set(clip_ids)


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
    from video_studio.ripple import resize
    return resize(project, clip_id, start, end, offset)


def move_clips(project, clip_ids, delta):
    from video_studio.ripple import move
    return move(project, clip_ids, delta)


def delete_clips(project, clip_ids):
    """Elimina solo los clips indicados y conserva los tiempos restantes."""
    from video_studio.ripple import block_spans, neighboring_blocks
    ids = set(clip_ids)
    if not ids or not project.clips:
        return False
    removed_subtitles = {clip.id.removeprefix("subtitle:") for clip in subtitle_clips(project) if clip.id in ids}
    for clip in project.clips:
        if clip.id in removed_subtitles:
            clip.subtitle_removed = True
    remaining = [clip for clip in project.clips if clip.id not in ids]
    if len(remaining) == len(project.clips) and not removed_subtitles:
        return False
    removed_music = any(c.kind == "music" and c.id in ids for c in project.clips)
    project.clips = remaining
    if removed_music and not any(c.kind == "music" for c in remaining):
        project.music = {}
    spans = block_spans(project)
    neighbors = set(neighboring_blocks(project))
    project.block_links = [[a, b] for a, b in project.block_links
                           if (a, b) in neighbors and spans[a][1] == spans[b][0]]
    return True


def resize_automatic(project, scene_id, duration):
    """Reorganiza las escenas iniciales solo si ninguna fue editada manualmente."""
    if project.clips is None or any(not clip.automatic or (clip.kind == "audio" and clip.subtitle_shift)
                                    for clip in project.clips if clip.kind != "music"):
        return False
    # Un borrado parcial o completo también es una edición del montaje.
    for scene in project.scenes:
        kinds = {clip.kind for clip in project.clips if clip.scene_id == scene.id}
        if not ({"image"} if scene.visual_only else {"image", "audio"}) <= kinds:
            return False
    live = live_scene_ids(project)
    if scene_id not in live:
        return False
    lengths = {scene.id: max((c.end - c.start for c in project.clips if c.scene_id == scene.id and c.kind != "music"),
                             default=DEFAULT_FRAMES) for scene in project.scenes if scene.id in live}
    lengths[scene_id] = duration
    start = 0
    for scene in project.scenes:
        if scene.id not in live:
            continue
        for clip in project.clips:
            if clip.scene_id == scene.id:
                clip.start, clip.end, clip.offset = start, start + lengths[scene.id], 0
        start += lengths[scene.id]
    sync_music_extent(project)
    return True
