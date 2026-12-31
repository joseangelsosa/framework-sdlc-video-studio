"""División no destructiva de clips y sus referencias de origen."""
from copy import deepcopy
from dataclasses import replace
from uuid import uuid4

from video_studio.ripple import groups_for, validate_links
from video_studio.timeline import editor_clips, validate_clips


def split_clips(project, ids, frame):
    if type(frame) is not int or frame < 0 or not isinstance(ids, list) or not ids:
        raise ValueError("Selecciona clips y una marca válida")
    clips = {c.id: c for c in editor_clips(project)}
    if any(key not in clips for key in ids):
        raise ValueError("Clip desconocido")
    groups = groups_for(project, include_block_links=False)
    selected_groups = {groups[key] for key in ids}
    targets = {key for key, group in groups.items() if group in selected_groups}
    subtitle_cuts = {}
    for key in ids:
        clip = clips[key]
        if clip.kind == "subtitle":
            voice_id = key.removeprefix("subtitle:")
            subtitle_cuts[voice_id] = clips[voice_id].start + frame - clip.start
    cuts = {}
    skipped = []
    for key in targets:
        clip = clips[key]
        if clip.kind == "subtitle":
            continue
        at = subtitle_cuts.get(key, frame)
        if clip.start < at < clip.end:
            cuts[key] = at
        else:
            skipped.append(key)
    # Los subtítulos siempre comparten el intervalo fuente de su voz.
    for key in targets:
        clip = clips[key]
        if clip.kind == "subtitle":
            voice_id = key.removeprefix("subtitle:")
            if voice_id not in cuts:
                cut = clips[voice_id].start + frame - clip.start
                if clips[voice_id].start < cut < clips[voice_id].end:
                    cuts[voice_id] = cut
                else:
                    skipped.append(key)
    if not cuts:
        raise ValueError("Ningún clip atraviesa la marca")
    scenes = {s.id: s for s in project.scenes}
    added = {}
    result = []
    for clip in project.clips:
        if clip.id not in cuts:
            result.append(clip)
            continue
        at = cuts[clip.id]
        owner = clip.scene_id
        if owner and owner not in added:
            scene = deepcopy(scenes[owner])
            scene.id = uuid4().hex
            scene.split_fragment = True
            added[owner] = scene
        right_owner = added[owner].id if owner else ""
        left = replace(clip, end=at, automatic=False)
        right = replace(clip, id=uuid4().hex, scene_id=right_owner, start=at,
                        offset=clip.offset + at - clip.start if clip.kind != "image" else clip.offset,
                        automatic=False)
        result.extend((left, right))
    # Las escenas divididas conservan el audio fuente y reparten sus frases.
    from video_studio.subtitles import split_scene_cues
    for clip in project.clips:
        if clip.kind == "audio" and clip.id in cuts and clip.scene_id in added:
            cut = clip.offset + cuts[clip.id] - clip.start
            split_scene_cues(scenes[clip.scene_id], added[clip.scene_id], cut, project.clips)
    controls = dict(project.video_audio_controls)
    for original, right in zip([c for c in project.clips if c.id in cuts],
                               [result[i + 1] for i, c in enumerate(result[:-1]) if c.id in cuts]):
        if original.id in controls:
            controls[right.id] = dict(controls[original.id])
    old_clips, old_scenes, old_links = project.clips, project.scenes, project.block_links
    project.clips = result
    project.scenes = [*old_scenes, *added.values()]
    # Los enlaces de frontera que dejan de tocarse se eliminan.
    project.block_links = []
    try:
        from video_studio.ripple import neighboring_blocks, block_spans
        spans = block_spans(project)
        neighbors = set(neighboring_blocks(project))
        candidates = [[added[a].id if a in added else a, b] for a, b in old_links]
        project.block_links = [pair for pair in candidates if tuple(pair) in neighbors
                               and spans[pair[0]][1] == spans[pair[1]][0]]
        validate_clips(project)
        validate_links(project)
    except Exception:
        project.clips, project.scenes, project.block_links = old_clips, old_scenes, old_links
        raise
    for owner in added:
        scenes[owner].split_fragment = True
    project.video_audio_controls = controls
    return skipped
