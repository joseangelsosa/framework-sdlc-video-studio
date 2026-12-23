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
                or len(cue.text) > 160):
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


def timeline_cues(project, include_disabled=False):
    """Devuelve frases en tiempos del montaje, respetando los recortes de voz."""
    if not project.subtitles_enabled and not include_disabled:
        return []
    clips = project.clips or []
    scenes = {scene.id: scene for scene in project.scenes}
    result = []
    from video_studio.narration import narration_status
    for clip in sorted(subtitle_clips(project), key=lambda c: c.start):
        scene = scenes[clip.scene_id]
        if not scene.audio or not scene.script.strip() or narration_status(scene, project.narration_defaults, project.pronunciations) != "Lista":
            continue
        for cue in scene_cues(scene, clips):
            start = max(cue.start, clip.offset)
            end = min(cue.end, clip.offset + clip.end - clip.start)
            if start < end:
                result.append(Cue(clip.start + start - clip.offset, clip.start + end - clip.offset, cue.text))
    return result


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
