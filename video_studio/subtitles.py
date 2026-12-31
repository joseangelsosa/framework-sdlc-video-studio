"""Frases de subtítulos en tiempos del audio fuente y composición de su capa."""
from dataclasses import asdict, dataclass
import math
import re

from video_studio.timeline import FPS, subtitle_clips


@dataclass(frozen=True)
class Cue:
    start: int
    end: int
    text: str


def estimate_cues(text, duration):
    """Distribuye las frases según su longitud sobre los fotogramas del audio."""
    words = text.split()
    if not words or duration <= 0:
        return []
    phrases = []
    current = []
    for word in words:
        if current and len(" ".join([*current, word])) > 72:
            phrases.append(" ".join(current))
            current = []
        current.append(word)
        if re.search(r'[.!?。…]["”’)]*$', word):
            phrases.append(" ".join(current))
            current = []
    if current:
        phrases.append(" ".join(current))
    while len(phrases) > duration:
        phrases[-2:] = [" ".join(phrases[-2:])]
    weight = sum(len(phrase) for phrase in phrases)
    cues = []
    consumed = 0
    start = 0
    for index, phrase in enumerate(phrases):
        consumed += len(phrase)
        remaining = len(phrases) - index - 1
        end = min(duration - remaining, max(start + 1, round(duration * consumed / weight)))
        cues.append(Cue(start, end, phrase))
        start = end
    return cues


def source_duration(scene, clips):
    seconds = scene.narration.get("duration_seconds")
    if type(seconds) in (float, int) and math.isfinite(seconds) and seconds > 0:
        return max(1, round(seconds * FPS))
    return max((clip.offset + clip.end - clip.start for clip in clips
                if clip.scene_id == scene.id and clip.kind == "audio"),
               default=0)


def validate_cues(cues, duration):
    previous = 0
    for cue in cues:
        if (type(cue.start) is not int or type(cue.end) is not int or cue.start < previous
                or cue.end <= cue.start or cue.end > duration or not isinstance(cue.text, str) or not cue.text.strip()
                or len(cue.text) > 10000):
            raise ValueError("Cada frase necesita texto y tiempos válidos sin solaparse dentro del audio")
        previous = cue.end


def scene_cues(scene, clips):
    duration = source_duration(scene, clips)
    if scene.subtitle_cues is None:
        return estimate_cues(scene.script, duration)
    cues = [Cue(**item) for item in scene.subtitle_cues]
    validate_cues(cues, duration)
    return cues


def retime_cues(items, previous_duration, duration):
    """Ajusta los tiempos de las frases manuales sin cambiar textos ni orden."""
    if items is None:
        return None
    cues = [Cue(**item) for item in items]
    validate_cues(cues, previous_duration)
    if not cues or previous_duration == duration:
        return [asdict(cue) for cue in cues]
    if duration < len(cues):
        raise ValueError("La nueva narración es demasiado corta para conservar todos los subtítulos editados")
    result = []
    cursor = 0
    for index, cue in enumerate(cues):
        remaining = len(cues) - index - 1
        start = max(cursor, min(duration - remaining - 1, round(cue.start * duration / previous_duration)))
        end = min(duration - remaining, max(start + 1, round(cue.end * duration / previous_duration)))
        result.append(Cue(start, end, cue.text))
        cursor = end
    validate_cues(result, duration)
    return [asdict(cue) for cue in result]


def split_text(text, fraction):
    """Divide por una frontera de palabra cercana al corte, conservando el separador."""
    text = text.strip()
    if len(text) < 2:
        raise ValueError("No hay texto suficiente para dividir la frase")
    target = max(1, min(len(text)-1, round(len(text)*fraction)))
    boundaries = [(m.start(), m.end()) for m in re.finditer(r"\s+", text)
                  if m.start() > 0 and m.end() < len(text)]
    if boundaries:
        a, b = min(boundaries, key=lambda pair: abs((pair[0]+pair[1])/2-target))
        return text[:a], text[b:], " "
    return text[:target], text[target:], ""


def display_cues(project, include_disabled=True, ready=False):
    """Compone las frases visibles y sus extensiones en fotogramas de montaje."""
    if not include_disabled and not project.subtitles_enabled:
        return []
    clips = project.clips or []
    scenes = {scene.id: scene for scene in project.scenes}
    result = []
    if ready:
        from video_studio.narration import narration_status
    for clip in sorted(subtitle_clips(project), key=lambda c: c.start):
        scene = scenes[clip.scene_id]
        if ready and (not scene.audio or not scene.script.strip() or
                      narration_status(scene, project.narration_defaults, project.pronunciations) != "Lista"):
            continue
        limit = clip.offset + clip.end - clip.start
        for index, cue in enumerate(scene_cues(scene, clips)):
            start, end = max(cue.start, clip.offset), min(cue.end, limit)
            if start >= end:
                continue
            tail = scene.subtitle_extensions.get(str(cue.start), 0) if cue.end == limit else 0
            base_start = clip.start+start-clip.offset
            base_end = clip.start+end-clip.offset+tail
            position = scene.subtitle_positions.get(str(cue.start))
            shown_start = base_start + (position["offset"] if position else 0)
            shown_end = shown_start + position["duration"] if position else base_end
            result.append(dict(id=clip.id, index=index, scene=scene.id, sourceStart=cue.start,
                               sourceEnd=cue.end, start=shown_start, end=shown_end, tail=tail,
                               baseStart=base_start, baseEnd=base_end, positioned=bool(position), text=cue.text))
    return sorted(result, key=lambda row: (row["start"], row["end"]))


def validate_display(project):
    rows = display_cues(project)
    if any(r["start"] < 0 or r["end"] <= r["start"] for r in rows):
        raise ValueError("Posición de subtítulo inválida")
    if any(a["end"] > b["start"] for a, b in zip(rows, rows[1:])):
        raise ValueError("Los subtítulos no pueden solaparse")


def timeline_cues(project, include_disabled=False):
    """Devuelve las mismas frases que muestra el montaje, solo para voces listas."""
    return [Cue(row["start"], row["end"], row["text"])
            for row in display_cues(project, include_disabled, ready=True)]


def place_display_cue(project, clip_id, index, start, end):
    """Sitúa una frase en el montaje sin alterar el audio fuente."""
    if any(type(n) is not int for n in (index, start, end)) or start < 0 or end <= start:
        raise ValueError("Posición de subtítulo inválida")
    row = next((r for r in display_cues(project) if r["id"] == clip_id and r["index"] == index), None)
    if row is None:
        raise ValueError("Frase de subtítulo desconocida")
    clip = next(c for c in subtitle_clips(project) if c.id == clip_id)
    if clip.subtitle_linked and not row["positioned"]:
        raise ValueError("Desvincula los subtítulos de la narración para mover la frase")
    scene = next(s for s in project.scenes if s.id == clip.scene_id)
    scene.subtitle_positions[str(row["sourceStart"])] = dict(offset=start-row["baseStart"], duration=end-start)
    validate_display(project)


def place_display_group(project, clip_id, delta):
    """Desplaza todas las frases de un bloque desvinculado sin mover la voz."""
    if type(delta) is not int:
        raise ValueError("Desplazamiento inválido")
    clip = next((c for c in subtitle_clips(project) if c.id == clip_id), None)
    if clip is None or clip.subtitle_linked:
        raise ValueError("Desvincula los subtítulos de la narración")
    rows = [r for r in display_cues(project) if r["id"] == clip_id]
    if not rows:
        raise ValueError("El bloque no contiene frases")
    scene = next(s for s in project.scenes if s.id == clip.scene_id)
    for row in rows:
        scene.subtitle_positions[str(row["sourceStart"])] = dict(
            offset=row["start"]+delta-row["baseStart"], duration=row["end"]-row["start"])
    validate_display(project)


def split_scene_cues(scene, right, cut, clips):
    """Reparte las frases de dos fragmentos que comparten un audio fuente."""
    left_rows, right_rows = [], []
    left_ext, right_ext, left_pos, right_pos = {}, {}, {}, {}
    for cue in scene_cues(scene, clips):
        tail = scene.subtitle_extensions.get(str(cue.start), 0)
        position = scene.subtitle_positions.get(str(cue.start))
        if cue.end <= cut:
            left_rows.append(asdict(cue))
            if tail: left_ext[str(cue.start)] = tail
            if position: left_pos[str(cue.start)] = position
        elif cue.start >= cut:
            right_rows.append(asdict(cue))
            if tail: right_ext[str(cue.start)] = tail
            if position: right_pos[str(cue.start)] = position
        else:
            try:
                a, b, separator = split_text(cue.text, (cut-cue.start)/(cue.end-cue.start))
            except ValueError:
                # Un solo carácter queda en el fragmento más largo.
                a, b = (cue.text, "") if cut-cue.start >= cue.end-cut else ("", cue.text)
                separator = ""
            if a: left_rows.append(asdict(Cue(cue.start, cut, a)))
            if b: right_rows.append(asdict(Cue(cut, cue.end, b)))
            scene.subtitle_breaks[str(cut)] = separator
            right.subtitle_breaks[str(cut)] = separator
            if tail and b: right_ext[str(cut)] = tail
            if position and a and b:
                first = max(1, min(position["duration"]-1, round(position["duration"]*(cut-cue.start)/(cue.end-cue.start))))
                left_pos[str(cue.start)] = dict(offset=position["offset"], duration=first)
                right_pos[str(cut)] = dict(offset=position["offset"]+first-(cut-cue.start),
                                           duration=max(1, position["duration"]-first))
            elif position and a: left_pos[str(cue.start)] = position
            elif position and b:
                right_pos[str(cut)] = dict(offset=position["offset"]-(cut-cue.start), duration=position["duration"])
    scene.subtitle_positions, right.subtitle_positions = left_pos, right_pos
    scene.subtitle_cues, right.subtitle_cues = left_rows, right_rows
    scene.subtitle_extensions, right.subtitle_extensions = left_ext, right_ext


def split_display_cue(project, clip_id, index, frame):
    rows = display_cues(project)
    row = next((r for r in rows if r["id"] == clip_id and r["index"] == index), None)
    if row is None or type(frame) is not int or not row["start"] < frame < row["end"]:
        raise ValueError("Sitúa el cursor dentro de la frase")
    clip = next(c for c in subtitle_clips(project) if c.id == clip_id)
    scene = next(s for s in project.scenes if s.id == clip.scene_id)
    cut = clip.offset + frame - clip.start
    cues = scene_cues(scene, project.clips or [])
    cue = cues[index]
    a, b, separator = split_text(cue.text, (frame-row["start"])/(row["end"]-row["start"]))
    if row["positioned"]:
        native_start = max(cue.start, clip.offset)
        native_end = min(cue.end, clip.offset+clip.end-clip.start)
        if native_end-native_start < 2:
            raise ValueError("El intervalo fuente es demasiado corto para dividir")
        cut = max(native_start+1, min(native_end-1, native_start + round(
            (native_end-native_start)*(frame-row["start"])/(row["end"]-row["start"]))))
        cues[index:index+1] = [Cue(cue.start, cut, a), Cue(cut, cue.end, b)]
        scene.subtitle_positions.pop(str(cue.start), None)
        scene.subtitle_extensions.pop(str(cue.start), None)
        right_base = row["baseStart"] + cut-native_start
        scene.subtitle_positions[str(cue.start)] = dict(offset=row["start"]-row["baseStart"],
                                                         duration=frame-row["start"])
        scene.subtitle_positions[str(cut)] = dict(offset=frame-right_base, duration=row["end"]-frame)
        scene.subtitle_breaks[str(cut)] = separator
        scene.subtitle_cues = [asdict(c) for c in cues]
        return
    if not cue.start < cut < cue.end:
        # Una frase unida puede continuar sobre el siguiente clip de voz.
        target = next((c for c in subtitle_clips(project) if c.start <= frame < c.end
                       and c.scene_id != scene.id), None)
        if not row["tail"] or target is None:
            raise ValueError("Sitúa el corte dentro de un clip de voz")
        other = next(s for s in project.scenes if s.id == target.scene_id)
        other_cues = scene_cues(other, project.clips or [])
        start = target.offset + frame - target.start
        limit = target.offset + target.end - target.start
        end = min(limit, start + row["end"] - frame)
        other_cues.append(Cue(start, end, b))
        other_cues.sort(key=lambda c: c.start)
        validate_cues(other_cues, source_duration(other, project.clips or []))
        cues[index] = Cue(cue.start, cue.end, a)
        scene.subtitle_extensions[str(cue.start)] = max(0, frame - clip.end)
        scene.subtitle_breaks[str(cut)] = separator
        other.subtitle_breaks[str(start)] = separator
        extra = max(0, row["end"] - target.end)
        if extra: other.subtitle_extensions[str(start)] = extra
        scene.subtitle_cues = [asdict(c) for c in cues]
        other.subtitle_cues = [asdict(c) for c in other_cues]
        return
    cues[index:index+1] = [Cue(cue.start, cut, a), Cue(cut, cue.end, b)]
    tail = scene.subtitle_extensions.pop(str(cue.start), 0)
    if tail: scene.subtitle_extensions[str(cut)] = tail
    scene.subtitle_breaks[str(cut)] = separator
    scene.subtitle_cues = [asdict(c) for c in cues]


def join_display_cues(project, clip_id, index):
    """Une una frase con la anterior y conserva su intervalo en el montaje."""
    rows = display_cues(project)
    pos = next((i for i, r in enumerate(rows) if r["id"] == clip_id and r["index"] == index), -1)
    if pos <= 0:
        raise ValueError("No hay una frase anterior")
    left, right = rows[pos-1], rows[pos]
    if left["end"] > right["start"]:
        raise ValueError("Las frases se solapan")
    clips = {c.id: c for c in subtitle_clips(project)}
    lc, rc = clips[left["id"]], clips[right["id"]]
    scenes = {s.id: s for s in project.scenes}
    ls, rs = scenes[lc.scene_id], scenes[rc.scene_id]
    l_cues, r_cues = scene_cues(ls, project.clips or []), scene_cues(rs, project.clips or [])
    li, ri = left["index"], right["index"]
    a, b = l_cues[li], r_cues[ri]
    separator = rs.subtitle_breaks.get(str(b.start), " ")
    legacy_duplicate = (ls is not rs and ls.split_fragment and rs.split_fragment and ls.audio
                        and ls.audio == rs.audio and a == b
                        and lc.offset + lc.end-lc.start == rc.offset)
    combined = a.text if legacy_duplicate else a.text.rstrip() + separator + b.text.lstrip()
    # La posición visible puede ser independiente de los tiempos del audio.
    if left["positioned"] or right["positioned"]:
        l_cues[li] = Cue(a.start, a.end, combined)
        if ls is rs:
            del l_cues[ri]
            ls.subtitle_cues = [asdict(c) for c in l_cues]
        else:
            del r_cues[ri]
            ls.subtitle_cues, rs.subtitle_cues = [asdict(c) for c in l_cues], [asdict(c) for c in r_cues]
        ls.subtitle_positions[str(a.start)] = dict(offset=left["start"]-left["baseStart"],
                                                   duration=right["end"]-left["start"])
        ls.subtitle_extensions.pop(str(a.start), None)
        rs.subtitle_positions.pop(str(b.start), None)
        rs.subtitle_extensions.pop(str(b.start), None)
        rs.subtitle_breaks.pop(str(b.start), None)
        validate_display(project)
        return
    if ls is rs:
        if ri != li+1:
            raise ValueError("Hay otras frases entre los bloques")
        l_cues[li:ri+1] = [Cue(a.start, b.end, combined)]
        tail = ls.subtitle_extensions.pop(str(b.start), 0)
        ls.subtitle_extensions.pop(str(a.start), None)
        if tail: ls.subtitle_extensions[str(a.start)] = tail
        ls.subtitle_breaks.pop(str(b.start), None)
        ls.subtitle_cues = [asdict(c) for c in l_cues]
    else:
        # La extensión queda anclada al final del clip anterior.
        limit = lc.offset + lc.end - lc.start
        if li+1 < len(l_cues) and l_cues[li+1].start < limit:
            raise ValueError("Hay otra frase antes del final del clip")
        if any(r["id"] != right["id"] and r["scene"] == rs.id and r["index"] == ri for r in rows):
            raise ValueError("La frase pertenece a varios recortes")
        l_cues[li] = Cue(a.start, limit, combined)
        del r_cues[ri]
        extension = right["end"] - lc.end
        ls.subtitle_extensions.pop(str(a.start), None)
        if extension > 0: ls.subtitle_extensions[str(a.start)] = extension
        rs.subtitle_extensions.pop(str(b.start), None)
        rs.subtitle_breaks.pop(str(b.start), None)
        validate_cues(l_cues, source_duration(ls, project.clips or []))
        validate_cues(r_cues, source_duration(rs, project.clips or []))
        ls.subtitle_cues, rs.subtitle_cues = [asdict(c) for c in l_cues], [asdict(c) for c in r_cues]


def write_sequence(cues, total, width, height, size, directory, color="white", opacity=0.68, cancellation=None):
    """Prepara una secuencia PNG con duraciones de fotogramas para FFmpeg."""
    from pathlib import Path
    from video_studio.subtitle_image import render_subtitle

    directory = Path(directory)
    images = {}
    entries = []
    cursor = 0

    def append(text, frames):
        if cancellation is not None:
            cancellation.check()
        if frames <= 0:
            return
        if text not in images:
            name = f"subtitle-{len(images)}.png"
            render_subtitle(text, width, height, size, directory / name, color, opacity)
            images[text] = name
        entries.append((images[text], frames))

    for cue in cues:
        if cue.start < cursor:
            raise ValueError("Los subtítulos de voz se solapan")
        append("", cue.start - cursor)
        append(cue.text, cue.end - cue.start)
        cursor = cue.end
    append("", total - cursor)
    lines = ["ffconcat version 1.0"]
    for name, frames in entries:
        lines.extend((f"file '{name}'", "option framerate 30", f"duration {frames / FPS:.12f}"))
    if entries:
        lines.extend((f"file '{entries[-1][0]}'", "option framerate 30"))
    (directory / "subtitles.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
