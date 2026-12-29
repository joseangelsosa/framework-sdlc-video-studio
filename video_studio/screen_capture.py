"""Validación y colocación de capturas de pantalla en la pista visual."""
from uuid import uuid4

from video_studio.image_track import MAX_IMAGE
from video_studio.package_import import image_matches
from video_studio.project import store_asset
from video_studio.project import Scene
from video_studio.ripple import block_spans, neighboring_blocks, validate_links
from video_studio.timeline import Clip, FPS, sync_music_extent, validate_clips
from video_studio.video_clips import capture_position, prepare_insertion
from video_studio.render import run


def insert_capture_image(project, directory, frame, data):
    if project.clips is None or len(data) > MAX_IMAGE or not image_matches("capture.png", data):
        raise ValueError("Captura de imagen inválida o superior a 25 MiB")
    start = capture_position(project, frame)
    end = start + 2 * FPS
    moved, links = prepare_insertion(project, start, end - start)
    old_clips, old_scenes, old_links = project.clips, project.scenes, project.block_links
    scene = Scene(visual_only=True, linked=False)
    destination = None
    try:
        destination = store_asset(directory, scene, "image", "capture.png", data)
        clip = Clip(uuid4().hex, scene.id, "image", start, end, automatic=False)
        project.clips = [moved[c.id] for c in old_clips] + [clip]
        project.scenes = [*old_scenes, scene]
        project.block_links = []
        spans = block_spans(project)
        neighbors = set(neighboring_blocks(project))
        project.block_links = [pair for pair in links if tuple(pair) in neighbors
                               and spans[pair[0]][1] == spans[pair[1]][0]]
        validate_clips(project)
        validate_links(project)
    except Exception:
        project.clips, project.scenes, project.block_links = old_clips, old_scenes, old_links
        if destination:
            destination.unlink(missing_ok=True)
        raise
    from video_studio.video_range import automatic_range
    if not automatic_range(project) and project.video_end is not None and end > project.video_end:
        project.video_end = end
    sync_music_extent(project)
    return scene, clip


def normalize_capture(source, destination, ffmpeg):
    """Produce un MP4 sin audio con reloj y dimensiones compatibles con el editor."""
    run([ffmpeg, "-v", "error", "-y", "-i", str(source), "-map", "0:v:0", "-an",
         "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2,fps=30,format=yuv420p",
         "-c:v", "libx264", "-preset", "veryfast", "-movflags", "+faststart", str(destination)])
