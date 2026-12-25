"""Colocación de imágenes externas en los huecos del track visual."""
from pathlib import Path
from uuid import uuid4

from video_studio.project import Scene, store_asset
from video_studio.timeline import Clip, FPS, sync_music_extent
from video_studio.video_range import automatic_range

CURTAIN_FRAMES = 2 * FPS
MAX_IMAGE = 25 * 1024 * 1024


def curtain_position(project, frame):
    if type(frame) is not int or not 0 <= frame <= 24 * 60 * 60 * FPS:
        raise ValueError("Posición de imagen inválida")
    start = 0 if automatic_range(project) else project.video_start
    frame = max(start, frame)
    clips = sorted((c for c in project.clips or [] if c.kind in ("image", "video")), key=lambda c: c.start)
    if not clips:
        return frame, frame + CURTAIN_FRAMES
    for left, right in zip(clips, clips[1:]):
        if left.end == right.start and "video" in (left.kind, right.kind) and abs(frame - right.start) <= 6:
            return right.start, right.start + CURTAIN_FRAMES
    if frame < clips[0].start:
        return start, clips[0].start
    if any(c.start <= frame < c.end for c in clips):
        frame = clips[-1].end
    previous = next((c for c in reversed(clips) if c.end <= frame), None)
    following = next((c for c in clips if c.start > frame), None)
    start = max(start, previous.end) if previous else frame
    return start, following.start if following else start + CURTAIN_FRAMES


def add_curtain(project, directory, frame, filename, data):
    from video_studio.package_import import image_matches

    if project.clips is None:
        raise ValueError("Inicializa la línea de tiempo antes de añadir imágenes")
    if len(data) > MAX_IMAGE or not image_matches(filename, data):
        raise ValueError("Imagen incompatible o superior a 25 MiB")
    start, end = curtain_position(project, frame)
    from dataclasses import replace
    from video_studio.ripple import groups_for, solve, block_spans, neighboring_blocks, validate_links
    from video_studio.timeline import editor_clips, validate_clips
    previous_clips, previous_links = project.clips, project.block_links
    spans = block_spans(project)
    links = [pair for pair in previous_links if not (spans[pair[0]][1] == start == spans[pair[1]][0])]
    visual = sorted((c for c in previous_clips if c.kind in ("image", "video") and c.end > start),
                    key=lambda c: c.start)
    if visual and visual[0].start < end:
        groups = groups_for(replace(project, block_links=links))
        original = editor_clips(project)
        moved = solve(original, original, groups, {groups[visual[0].id]: end - visual[0].start}, 1)
        by_id = {c.id: c for c in moved}
        project.clips = [by_id[c.id] for c in previous_clips]
        project.block_links = links
    scene = Scene(visual_only=True, linked=False)
    try:
        store_asset(directory, scene, "image", filename, data)
    except Exception:
        project.clips, project.block_links = previous_clips, previous_links
        raise
    clip = Clip(uuid4().hex, scene.id, "image", start, end, automatic=False)
    project.scenes.append(scene)
    project.clips.append(clip)
    if not automatic_range(project) and project.video_end is not None and end > project.video_end:
        project.video_end = end
    sync_music_extent(project)
    return scene, clip
