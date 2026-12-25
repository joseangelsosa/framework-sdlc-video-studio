"""Enlaces entre bloques y desplazamientos de la línea de tiempo."""
from dataclasses import replace
from copy import deepcopy

from video_studio.timeline import editor_clips, subtitle_clips, sync_music_extent, validate_clips


def block_spans(project):
    linked = {s.id for s in project.scenes if s.linked}
    spans = {}
    for c in project.clips or []:
        if c.kind in ("image", "audio") and c.scene_id in linked:
            if c.scene_id not in spans:
                spans[c.scene_id] = [c.start, c.end, set()]
            span = spans[c.scene_id]
            span[0], span[1] = min(span[0], c.start), max(span[1], c.end)
            span[2].add(c.kind)
    return {key: (start, end) for key, (start, end, kinds) in spans.items()
            if kinds == {"image", "audio"}}


def neighboring_blocks(project):
    spans = block_spans(project)
    order = sorted(spans, key=lambda key: (spans[key][0], spans[key][1], key))
    return list(zip(order, order[1:]))


def validate_links(project):
    spans = block_spans(project)
    neighbors = set(neighboring_blocks(project))
    seen = set()
    if not isinstance(project.block_links, list):
        raise ValueError("Enlaces de bloque inválidos")
    for pair in project.block_links:
        if (not isinstance(pair, list) or len(pair) != 2 or
                any(not isinstance(key, str) for key in pair)):
            raise ValueError("Enlace de bloque inválido")
        a, b = pair
        if (a, b) not in neighbors or (a, b) in seen or spans[a][1] != spans[b][0]:
            raise ValueError("Los bloques enlazados deben ser vecinos y estar pegados")
        seen.add((a, b))


def groups_for(project, omit_scene=None, include_block_links=True):
    """Agrupa clips unidos verticalmente y bloques unidos por sus bordes."""
    clips = editor_clips(project)
    parent = {c.id: c.id for c in clips}

    def find(key):
        while parent[key] != key:
            parent[key] = parent[parent[key]]
            key = parent[key]
        return key

    def union(a, b):
        parent[find(b)] = find(a)

    vertical = {s.id for s in project.scenes if s.linked}
    by_scene = {}
    for c in clips:
        if c.kind in ("image", "audio", "video", "video_audio") and c.scene_id in vertical:
            if c.scene_id in by_scene:
                union(by_scene[c.scene_id], c.id)
            else:
                by_scene[c.scene_id] = c.id
    for c in clips:
        if c.kind == "subtitle" and c.subtitle_linked:
            union(c.id.removeprefix("subtitle:"), c.id)
    for a, b in project.block_links or []:
        if include_block_links and omit_scene not in (a, b) and a in by_scene and b in by_scene:
            union(by_scene[a], by_scene[b])
    return {key: find(key) for key in parent}


def solve(original, edited, groups, seeds, direction):
    """Propaga desplazamientos entre vecinos sin cambiar su orden en cada pista."""
    displacement = {group: 0 for group in groups.values()}
    displacement.update(seeds)
    fixed = set(seeds)
    changed = {c.id: c for c in edited}
    pairs = []
    for kind in ("visual", "audio", "video_audio", "subtitle", "music"):
        track = sorted((c for c in original if ("visual" if c.kind in ("image", "video") else c.kind) == kind), key=lambda c: (c.start, c.end, c.id))
        pairs.extend(zip(track, track[1:]))
    for _ in range(len(displacement) + 1):
        updated = False
        for left, right in pairs:
            a, b = groups[left.id], groups[right.id]
            required = changed[left.id].end - changed[right.id].start
            if direction >= 0:
                value = displacement[a] + required
                if value > displacement[b]:
                    if b in fixed or a == b:
                        raise ValueError("El movimiento no cabe en la pista")
                    displacement[b] = value
                    updated = True
            else:
                value = displacement[b] - required
                if value < displacement[a]:
                    if a in fixed or a == b:
                        raise ValueError("El movimiento no cabe en la pista")
                    displacement[a] = value
                    updated = True
        if not updated:
            break
    else:
        raise ValueError("Los enlaces impiden este movimiento")
    result = []
    for c in edited:
        delta = displacement[groups[c.id]]
        start, end = c.start + delta, c.end + delta
        if start < 0 or end <= start or c.offset < 0:
            raise ValueError("El movimiento supera el inicio de la línea de tiempo")
        result.append(replace(c, start=start, end=end))
    return result


def apply_result(project, result):
    previous = project.clips
    updated = {c.id: c for c in result if c.kind != "subtitle"}
    for caption in (c for c in result if c.kind == "subtitle"):
        voice = updated[caption.id.removeprefix("subtitle:")]
        if caption.end - caption.start != voice.end - voice.start or caption.offset != voice.offset:
            raise ValueError("El subtítulo debe conservar el recorte de su narración")
        updated[voice.id] = replace(voice, subtitle_shift=caption.start - voice.start)
    project.clips = list(updated.values())
    try:
        validate_clips(project)
        validate_links(project)
    finally:
        project.clips = previous
    old = {c.id: c for c in previous}
    for c in updated.values():
        before = old[c.id]
        if (c.start, c.end, c.offset, c.subtitle_shift) != (before.start, before.end, before.offset, before.subtitle_shift):
            before.start, before.end, before.offset = c.start, c.end, c.offset
            before.subtitle_shift = c.subtitle_shift
            before.automatic = False
    sync_music_extent(project)


def limited(requested, calculate):
    """Reduce el gesto hasta el último fotograma posible si alcanza un límite."""
    try:
        return calculate(requested)
    except ValueError:
        sign = 1 if requested >= 0 else -1
        low, high = 0, abs(requested)
        best = calculate(0)
        while low < high:
            middle = (low + high + 1) // 2
            try:
                result = calculate(sign * middle)
            except ValueError:
                high = middle - 1
            else:
                low, best = middle, result
        return best


def place_visual(clips, groups, selected, delta):
    """Reordena desde el destino y propaga colisiones solo hacia la derecha."""
    visual = lambda c: c.kind in ("image", "video")
    moving = [c for c in clips if visual(c) and groups[c.id] in selected]
    anchor = min(moving, key=lambda c: c.start)
    target = anchor.start + delta
    for other in clips:
        if visual(other) and groups[other.id] not in selected and other.start < target < other.end:
            boundary = other.start if target - other.start <= other.end - target else other.end
            delta += boundary - target
            break
    proposed = [replace(c, start=c.start + delta, end=c.end + delta)
                if groups[c.id] in selected else c for c in clips]
    if any(c.start < 0 for c in proposed):
        raise ValueError("El movimiento supera el inicio de la línea de tiempo")
    pairs = []
    for kind in ("visual", "audio", "video_audio", "subtitle", "music"):
        track = sorted((c for c in proposed if ("visual" if visual(c) else c.kind) == kind),
                       key=lambda c: (c.start, groups[c.id] not in selected, c.end, c.id))
        pairs.extend(zip(track, track[1:]))
    shifts = dict.fromkeys(groups.values(), 0)
    for _ in range(len(shifts) + 1):
        changed = False
        for left, right in pairs:
            a, b = groups[left.id], groups[right.id]
            required = shifts[a] + left.end - right.start
            if required > shifts[b]:
                if b in selected or a == b:
                    raise ValueError("Los enlaces impiden colocar el clip")
                shifts[b] = required
                changed = True
        if not changed:
            return [replace(c, start=c.start + shifts[groups[c.id]], end=c.end + shifts[groups[c.id]])
                    for c in proposed]
    raise ValueError("Los enlaces impiden colocar el clip")


def move(project, clip_ids, delta):
    if type(delta) is not int or not isinstance(clip_ids, list) or not clip_ids or any(
            not isinstance(key, str) for key in clip_ids):
        raise ValueError("Movimiento inválido")
    clips = editor_clips(project)
    groups = groups_for(project)
    if any(key not in groups for key in clip_ids):
        raise ValueError("Elemento temporal desconocido")
    selected = {groups[key] for key in clip_ids}

    visual_move = any(c.kind in ("image", "video") and groups[c.id] in selected for c in clips)

    def calculate(amount):
        if visual_move:
            return place_visual(clips, groups, selected, amount)
        return solve(clips, clips, groups, dict.fromkeys(selected, amount), amount)

    apply_result(project, limited(delta, calculate))


def move_with_feedback(project, clip_ids, delta):
    """Explica cuando los enlaces de bloque impiden desplazar un visual."""
    groups = groups_for(project)
    selected_groups = {groups[key] for key in clip_ids if key in groups}
    visuals = [c for c in project.clips if c.id in clip_ids and c.kind in ("image", "video")]
    before = {c.id: c.start for c in visuals}
    linked_scenes = {c.scene_id for c in editor_clips(project) if groups.get(c.id) in selected_groups}
    linked = any(a in linked_scenes and b in linked_scenes for a, b in project.block_links)
    move(project, clip_ids, delta)
    after = {c.id: c.start for c in project.clips}
    if delta and before and linked and all(after[key] == start for key, start in before.items()):
        # Comprueba que soltar la cadena permitiría realmente el movimiento.
        independent = deepcopy(project)
        independent.block_links = []
        move(independent, clip_ids, delta)
        if any(c.id in before and c.start != before[c.id] for c in independent.clips):
            raise ValueError("Movimiento bloqueado por un enlace magnético. Desactiva la cadena entre bloques para moverlos por separado.")


def resize(project, clip_id, start, end, offset):
    if any(type(value) is not int for value in (start, end, offset)):
        raise ValueError("Ajuste inválido")
    clips = editor_clips(project)
    target = next((c for c in clips if c.id == clip_id), None)
    if target is None:
        raise ValueError("Elemento temporal desconocido")
    left, right = start - target.start, end - target.end
    if left == right and left:
        return move(project, [clip_id], left)
    if left and right or end <= start or offset < 0:
        raise ValueError("Ajuste inválido")
    edge = "left" if left else "right"
    requested = left or right
    if not requested:
        return
    # Los límites de la capa de subtítulos corresponden siempre a la misma voz fuente.
    if target.kind == "subtitle":
        target = next(c for c in clips if c.id == target.id.removeprefix("subtitle:"))
    groups = groups_for(project, omit_scene=target.scene_id)
    active = groups[target.id]
    spans = block_spans(project)
    neighbors = []
    for a, b in project.block_links or []:
        if edge == "left" and b == target.scene_id and target.start == spans[b][0]:
            neighbors.append(a)
        if edge == "right" and a == target.scene_id and target.end == spans[a][1]:
            neighbors.append(b)
    neighbor_groups = {groups[c.id] for c in clips if c.scene_id in neighbors and c.kind in ("image", "audio")}
    boundary = target.start if edge == "left" else target.end
    trimmed = {c.id for c in clips if c.kind != "subtitle" and groups[c.id] == active
               and (c.start if edge == "left" else c.end) == boundary}
    subtitled = {c.id for c in clips if c.kind == "subtitle" and c.id.removeprefix("subtitle:") in trimmed}

    def calculate(amount):
        edited = []
        for c in clips:
            if c.id not in trimmed and c.id not in subtitled:
                edited.append(c)
                continue
            if edge == "left":
                new_start = c.start + amount
                new_offset = max(0, c.offset + amount) if c.kind in ("audio", "video", "video_audio", "subtitle", "music") else c.offset
                edited.append(replace(c, start=new_start, offset=new_offset))
            else:
                edited.append(replace(c, end=c.end + amount))
        if any(c.start < 0 or c.end <= c.start for c in edited):
            raise ValueError("Duración inválida")
        seeds = {active: 0, **dict.fromkeys((groups[key] for key in subtitled), 0),
                 **dict.fromkeys(neighbor_groups, amount)}
        result = solve(clips, edited, groups, seeds, amount)
        return result

    apply_result(project, limited(requested, calculate))


def toggle_subtitle_link(project, audio_id):
    caption = next((c for c in subtitle_clips(project) if c.id == "subtitle:" + audio_id), None)
    if caption is None or not any(scene.id == caption.scene_id and scene.audio and scene.script.strip()
                                  for scene in project.scenes):
        raise ValueError("La narración no tiene subtítulos disponibles")
    voice = next(c for c in project.clips if c.id == audio_id)
    voice.subtitle_linked = not voice.subtitle_linked
    return voice.subtitle_linked


def toggle_link(project, left, right):
    pair = [left, right]
    if pair in project.block_links:
        project.block_links.remove(pair)
        return
    if (left, right) not in neighboring_blocks(project):
        raise ValueError("Selecciona dos bloques vecinos")
    spans = block_spans(project)
    clips = project.clips or []
    right_ids = [c.id for c in clips if c.scene_id == right and c.kind in ("image", "audio")]
    before = [replace(c) for c in clips]
    try:
        move(project, right_ids, spans[left][1] - spans[right][0])
        updated = block_spans(project)
        if updated[left] != spans[left] or updated[left][1] != updated[right][0]:
            raise ValueError("No hay espacio para unir estos bloques")
        project.block_links.append(pair)
        validate_links(project)
    except ValueError:
        project.clips = before
        if pair in project.block_links:
            project.block_links.remove(pair)
        raise
