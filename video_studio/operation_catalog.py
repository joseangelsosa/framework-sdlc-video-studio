"""Catálogo de operaciones visibles en el historial del editor."""
from dataclasses import dataclass

from video_studio.timeline import editor_clips


@dataclass(frozen=True)
class Operation:
    icon: str
    template: str


@dataclass(frozen=True)
class Description:
    icon: str
    text: str


OPERATIONS = {
    "capture_image": Operation("add_a_photo", "Capturar imagen · {target}"),
    "capture_video": Operation("screen_share", "Grabar pantalla · {target}"),
    "add_video": Operation("movie", "Añadir vídeo · {target}"),
    "split": Operation("content_cut", "Dividir · {target}"),
    "dissolve": Operation("blur_on", "Disolución de frontera · {target}"),
    "video_audio": Operation("volume_up", "Audio de vídeo · {target}"),
    "video_audio_toggle": Operation("check_box", "Activación de audio de vídeo · {target}"),
    "video_volume": Operation("volume_up", "Volumen de audio de vídeo · {target}"),
    "volumes": Operation("tune", "Volúmenes del proyecto"),
    "add_block": Operation("add_circle", "Añadir bloque · {target}"),
    "add_image": Operation("add_photo_alternate", "Añadir imagen al track · {target}"),
    "delete_block": Operation("delete", "Eliminar · {target}"),
    "move": Operation("open_with", "Desplazar · {target}"),
    "trim": Operation("content_cut", "Recortar · {target}"),
    "delete": Operation("delete", "Eliminar · {target}"),
    "link_pair": Operation("link", "Enlazar visual y voz · {target}"),
    "unlink_pair": Operation("link_off", "Separar visual y voz · {target}"),
    "link_subtitle": Operation("link", "Enlazar voz y subtítulos · {target}"),
    "unlink_subtitle": Operation("link_off", "Separar voz y subtítulos · {target}"),
    "link_blocks": Operation("link", "Enlace · {target}"),
    "unlink_blocks": Operation("link_off", "Separar · {target}"),
    "script": Operation("edit", "Guion · {target}"),
    "image": Operation("image", "Imagen · {target}"),
    "audio": Operation("graphic_eq", "Voz · {target}"),
    "narration": Operation("mic", "Narración · {target}"),
    "scene_voice": Operation("record_voice_over", "Voz · {target}"),
    "project_voice": Operation("record_voice_over", "Voz del proyecto · regenerar narraciones presentes"),
    "pronunciations": Operation("record_voice_over", "Pronunciación del proyecto"),
    "music": Operation("music_note", "Música · {target}"),
    "voice_volume": Operation("volume_up", "Volumen de voz · {target}"),
    "music_volume": Operation("volume_up", "Volumen de música · {target}"),
    "title": Operation("edit", "Título del proyecto"),
    "video_start": Operation("movie", "Inicio del vídeo"),
    "video_end": Operation("movie", "Fin del vídeo"),
    "video_auto": Operation("movie", "Intervalo del vídeo"),
    "video_colors": Operation("gradient", "Colores de fundido del vídeo"),
    "subtitles": Operation("subtitles", "Subtítulos · estilo o visibilidad"),
    "subtitle_split": Operation("content_cut", "Dividir frase de subtítulo · {target}"),
    "subtitle_join": Operation("merge", "Unir subtítulos · {target}"),
    "subtitle_move": Operation("open_with", "Desplazar frase de subtítulo · {target}"),
    "subtitle_timing": Operation("schedule", "Ajustar tiempo de subtítulo · {target}"),
    "subtitles_toggle": Operation("visibility", "Activación de subtítulos · {target}"),
    "audio_visibility": Operation("visibility", "Visibilidad y sonido de pista · {target}"),
    "music_toggle": Operation("check_box", "Activación de música · {target}"),
}

# Las operaciones de archivo pertenecen a la sesión y no al historial reversible.
FILE_OPERATIONS = {
    "create_guided_images": Operation("collections", "Crear vídeo desde imágenes y guion"),
    "download_ai_bundle": Operation("folder_zip", "Descargar paquetes para IA"),
    "download_ai_full": Operation("download", "Descargar ZIP con vídeo"),
    "download_ai_text": Operation("download", "Descargar ZIP sin vídeo"),
    "open_project": Operation("folder_open", "Abrir proyecto · seleccionar ZIP"),
    "save_project": Operation("save", "Guardar proyecto"),
}

RENDER_OPERATIONS = {
    "preview": Operation("play_arrow", "Reproducir el montaje"),
    "preview_start": Operation("first_page", "Ir al inicio del montaje"),
    "preview_pause": Operation("pause", "Pausar el montaje"),
    "preview_stop": Operation("stop", "Detener el montaje"),
    "preview_volume": Operation("volume_up", "Volumen de vista previa"),
    "preview_end": Operation("last_page", "Ir al final del montaje"),
    "cancel_render": Operation("stop_circle", "Cancelar generación de vídeo"),
}

APPLICATION_OPERATIONS = {
    "timeline_zoom": Operation("zoom_in", "Escala de la línea de tiempo"),
    "screen_capture": Operation("screen_share", "Capturar pantalla"),
    "about": Operation("info_outline", "Información de Video Studio"),
    "theme": Operation("brightness_6", "Alternar tema claro y oscuro"),
    "language": Operation("language", "Idioma de la interfaz"),
    "settings": Operation("settings", "Configuración"),
    "help": Operation("help_outline", "Abrir ayuda de Video Studio"),
}

PANEL_OPERATIONS = {
    "create_ai": Operation("auto_awesome", "Editar vídeo con prompt de IA"),
    "create_images": FILE_OPERATIONS["create_guided_images"],
    "create_manual": Operation("movie_edit", "Crear un proyecto de edición de vídeo"),
    "open": FILE_OPERATIONS["open_project"],
    "save": FILE_OPERATIONS["save_project"],
    "voice": Operation("record_voice_over", "Configurar voz del proyecto"),
    "pronunciation": Operation("spellcheck", "Configurar pronunciación del proyecto"),
    "fades": Operation("gradient", "Configurar colores de inicio y final"),
    "subtitles": Operation("subtitles", "Subtítulos"),
    "music": Operation("music_note", "Música de fondo"),
    "volumes": Operation("tune", "Configurar volúmenes del proyecto"),
}

HEADER_OPERATIONS = {
    "title": OPERATIONS["title"],
    **{key: PANEL_OPERATIONS[key] for key in
       ("save", "voice", "pronunciation", "fades", "subtitles", "music", "volumes")},
}

CLIP_NAMES = {"video": "Vídeo", "video_audio": "Audio de vídeo", "image": "Imagen", "audio": "Voz", "subtitle": "Subtítulos", "music": "Música"}
CLIP_PLURALS = {"video": "vídeos", "video_audio": "audios de vídeo", "image": "imágenes", "audio": "voces", "subtitle": "grupos de subtítulos", "music": "pistas de música"}


def describe(operation, project, scene_ids=(), clip_ids=()):
    """Resuelve los nombres visibles antes de eliminar los elementos."""
    spec = OPERATIONS[operation]
    numbers = {scene.id: i for i, scene in enumerate(project.scenes, 1)}
    selected = set(clip_ids)
    clips = [c for c in editor_clips(project) if c.id in selected]
    if len(clips) > 1:
        kinds = {c.kind for c in clips}
        target = f"{len(clips)} {CLIP_PLURALS[next(iter(kinds))] if len(kinds) == 1 else 'clips'}"
    elif clips:
        clip = clips[0]
        target = CLIP_NAMES[clip.kind]
        if clip.scene_id in numbers:
            target += f" · Bloque {numbers[clip.scene_id]}"
    elif operation == "music":
        target = project.music.get("title") or "Música de fondo"
    elif operation in ("voice_volume", "music_volume", "video_volume"):
        volume = getattr(project, operation)
        target = f"{volume * 100:.0f}%"
    elif operation == "subtitles_toggle":
        target = "Activados" if project.subtitles_enabled else "Desactivados"
    elif operation == "music_toggle":
        target = "Activada" if project.music_enabled else "Desactivada"
    else:
        blocks = [f"Bloque {numbers[s]}" for s in dict.fromkeys(scene_ids) if s in numbers]
        target = " y ".join(blocks) if blocks else "Proyecto"
    return Description(spec.icon, spec.template.format(target=target))


def markdown():
    lines = ["# Catálogo del historial", "",
             "Fuente de los iconos y textos del editor. Los elementos sustituyen a {target}.", "",
             "| Operación | Icono | Texto |", "|---|---|---|"]
    lines.extend(f"| {key} | {spec.icon} | {spec.template} |" for key, spec in OPERATIONS.items())
    lines.extend(["", "## Operaciones de archivo", "", "| Operación | Icono | Texto |", "|---|---|---|"])
    lines.extend(f"| {key} | {spec.icon} | {spec.template} |" for key, spec in FILE_OPERATIONS.items())
    lines.extend(["", "## Operaciones de generación", "", "| Operación | Icono | Texto |", "|---|---|---|"])
    lines.extend(f"| {key} | {spec.icon} | {spec.template} |" for key, spec in RENDER_OPERATIONS.items())
    lines.extend(["", "## Operaciones de aplicación", "", "| Operación | Icono | Texto |", "|---|---|---|"])
    lines.extend(f"| {key} | {spec.icon} | {spec.template} |" for key, spec in APPLICATION_OPERATIONS.items())
    lines.extend(["", "## Acciones de los paneles de proyecto", "", "| Acción | Icono | Texto |", "|---|---|---|"])
    lines.extend(f"| {key} | {spec.icon} | {spec.template} |" for key, spec in PANEL_OPERATIONS.items())
    lines.extend(["", "## Iconos de la cabecera", "", "| Acción | Icono | Texto |", "|---|---|---|"])
    lines.extend(f"| {key} | {spec.icon} | {spec.template} |" for key, spec in HEADER_OPERATIONS.items())
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    print(markdown(), end="")
