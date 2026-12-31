"""Límites de salida en fotogramas de la línea de tiempo."""
from dataclasses import replace


def montage_end(project):
    end = max((c.end for c in project.clips or []), default=0)
    if any(s.subtitle_positions or s.subtitle_extensions for s in project.scenes):
        from video_studio.subtitles import display_cues
        end = max(end, max((r["end"] for r in display_cues(project)), default=0))
    return end


def automatic_range(project):
    return (project.video_auto if project.video_auto is not None
            else project.video_start == 0 and project.video_end is None)


def current_bounds(project):
    if automatic_range(project):
        clips = project.clips or []
        start = min((c.start for c in clips), default=0)
        if any(s.subtitle_positions for s in project.scenes):
            from video_studio.subtitles import display_cues
            start = min(start, min((r["start"] for r in display_cues(project)), default=start))
        return start, montage_end(project)
    return project.video_start, project.video_end if project.video_end is not None else montage_end(project)


def video_range(project):
    start, stop = current_bounds(project)
    if not 0 <= start < stop:
        raise ValueError("El intervalo del vídeo debe tener duración positiva")
    return start, stop


def set_automatic(project):
    project.video_start, project.video_end, project.video_auto = 0, None, True


def set_boundary(project, side, frame):
    if type(frame) is not int or not 0 <= frame <= montage_end(project):
        raise ValueError("La marca debe estar dentro del montaje")
    start, end = current_bounds(project)
    if side == "start":
        start = frame
    elif side == "end":
        end = frame
    else:
        raise ValueError("Marca desconocida")
    if start >= end:
        raise ValueError("El inicio debe ser anterior al fin")
    project.video_start, project.video_end, project.video_auto = start, end, False


def cropped_clips(clips, start, end):
    return [replace(c, start=max(c.start, start) - start, end=min(c.end, end) - start,
                    offset=c.offset + max(0, start - c.start))
            for c in clips if c.start < end and c.end > start]


def music_fade(duration, start, video_end):
    """Filtro relativo al inicio de la música dentro del vídeo."""
    fade = min(2.0, video_end - start, video_end)
    if fade <= 0:
        return ""
    return f",afade=t=out:st={max(0.0, video_end - start - fade):.9f}:d={fade:.9f}"
