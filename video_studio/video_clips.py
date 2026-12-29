"""Importación e inserción atómica de vídeo en la pista visual."""
from dataclasses import replace
from pathlib import Path
import math
from uuid import uuid4

from video_studio.project import Scene, asset_path
from video_studio.render import probe
from video_studio.ripple import groups_for, solve, validate_links
from video_studio.timeline import Clip, FPS, editor_clips, validate_clips, sync_music_extent


def inspect_video(path, ffprobe="ffprobe"):
    info = probe(path, ffprobe)
    streams = info.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"
                  and not s.get("disposition", {}).get("attached_pic")), None)
    if not video or not video.get("width") or not video.get("height"):
        raise ValueError("El archivo no contiene vídeo válido")
    duration = None
    for value in (video.get("duration"), info.get("format", {}).get("duration")):
        try:
            seconds = float(value)
        except (ValueError, TypeError):
            continue
        if math.isfinite(seconds) and seconds > 0:
            duration = max(1, math.ceil(seconds * FPS - 1e-8))
            break
    if duration is None:
        raise ValueError("No se pudo determinar la duración del vídeo")
    return duration, any(s.get("codec_type") == "audio" for s in streams)


def insert_video(project, directory, source, frame, ffprobe="ffprobe", *, capture=False):
    source = Path(source)
    if project.clips is None or type(frame) is not int or frame < 0:
        raise ValueError("Posición de vídeo inválida")
    duration, has_audio = inspect_video(source, ffprobe)
    visual = sorted((c for c in project.clips if c.kind in ("image", "video")), key=lambda c: c.start)
    under = next((c for c in visual if c.start <= frame < c.end), None)
    previous = next((c for c in reversed(visual) if c.end <= (under.start if under else frame)), None)
    start = capture_position(project, frame) if capture else (previous.end if previous else 0)
    moved_by_id, retained_links = prepare_insertion(project, start, duration)
    scene = Scene(visual_only=True, linked=True)
    ref = "assets/" + uuid4().hex + source.suffix.lower()
    scene.video, scene.video_has_audio = ref, has_audio
    destination = asset_path(directory, ref)
    before = project.clips
    old_scenes, old_links = project.scenes, project.block_links
    try:
        project.clips = [moved_by_id[c.id] for c in before]
        project.clips += [Clip(uuid4().hex, scene.id, "video", start, start + duration, automatic=False),
                          Clip(uuid4().hex, scene.id, "video_audio", start, start + duration, automatic=False)]
        project.scenes = [*old_scenes, scene]
        project.block_links = []
        from video_studio.ripple import neighboring_blocks, block_spans
        spans = block_spans(project)
        neighbors = set(neighboring_blocks(project))
        project.block_links = [pair for pair in retained_links if tuple(pair) in neighbors
                               and spans[pair[0]][1] == spans[pair[1]][0]]
        validate_clips(project)
        validate_links(project)
        destination.parent.mkdir(parents=True, exist_ok=True)
        import shutil
        shutil.copyfile(source, destination)
    except Exception:
        project.clips, project.scenes, project.block_links = before, old_scenes, old_links
        destination.unlink(missing_ok=True)
        raise
    sync_music_extent(project)
    if capture:
        from video_studio.video_range import automatic_range
        if not automatic_range(project) and project.video_end is not None:
            project.video_end = max(project.video_end, start + duration)
    return scene, project.clips[-2]


def prepare_insertion(project, start, duration):
    visual = sorted((c for c in project.clips if c.kind in ("image", "video")), key=lambda c: c.start)
    original = editor_clips(project)
    from video_studio.ripple import block_spans
    spans = block_spans(project)
    # La inserción separa la frontera que ocupa el nuevo visual.
    retained_links = [pair for pair in project.block_links
                      if not (spans[pair[0]][1] == start and spans[pair[1]][0] == start)]
    groups = groups_for(replace(project, block_links=retained_links))
    seeds = {}
    following = next((c for c in visual if c.start >= start), None)
    if following and following.start < start + duration:
        seeds[groups[following.id]] = start + duration - following.start
    for clip in original:
        if clip.kind == "video_audio" and clip.start < start + duration and clip.end > start:
            group = groups[clip.id]
            seeds[group] = max(seeds.get(group, 0), start + duration - clip.start)
    # Propagar únicamente colisiones reales, incluso en las pistas enlazadas.
    if seeds:
        moved = solve(original, original, groups, seeds, 1)
    else:
        moved = original
    return {c.id: c for c in moved}, retained_links


def capture_position(project, frame):
    """Conserva el cursor en huecos y elige el borde próximo dentro de un visual."""
    if type(frame) is not int or not 0 <= frame <= 24 * 60 * 60 * FPS:
        raise ValueError("Posición de captura inválida")
    for clip in project.clips or []:
        if clip.kind in ("image", "video") and clip.start < frame < clip.end:
            return min((clip.start, clip.end), key=lambda edge: abs(edge - frame))
    return frame


def dissolve_key(left, right):
    return left.id + ":" + right.id


def dissolve_enabled(project, left, right):
    return project.dissolves.get(dissolve_key(left, right), True)


def visual_boundaries(project):
    """Fronteras contiguas en el orden de la pista visual."""
    visual = sorted((c for c in project.clips or [] if c.kind in ("image", "video")), key=lambda c: c.start)
    return [(a, b) for a, b in zip(visual, visual[1:]) if a.end == b.start]


def selected_dissolve_boundary(project, selected_ids, frame):
    """Resuelve la entrada del visual seleccionado o la frontera del cursor."""
    selected = [c for c in project.clips or [] if c.id in selected_ids and c.kind in ("image", "video")]
    pairs = visual_boundaries(project)
    if selected:
        return next(((a, b) for a, b in pairs if len(selected) == 1 and b.id == selected[0].id), None)
    return next(((a, b) for a, b in pairs if b.start == frame), None)
