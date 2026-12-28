"""Contrato de contenido para herramientas externas y su importación."""
import json
from pathlib import Path
import re

from video_studio.project import Project, Scene, store_asset
from video_studio.timeline import append_scene, frames, DEFAULT_FRAMES, FPS
from video_studio.image_track import CURTAIN_FRAMES

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}


def example():
    return {"version": 2, "title": "Mi vídeo", "blocks": [
        {"id": "INICIO", "role": "opening", "visual_only": True, "script": "",
         "image": "INICIO.png", "image_prompt": "Describe la cortinilla de apertura horizontal sin texto.", "duration_seconds": 2},
        {"id": "B001", "role": "content", "script": "Texto que se narrará en el primer corte.",
         "image": "B001.png", "image_prompt": "Describe la primera imagen horizontal sin texto.", "duration_seconds": 5},
        {"id": "B002", "role": "content", "script": "Texto que se narrará en el segundo corte.",
         "image": "B002.png", "image_prompt": "Describe la segunda imagen horizontal sin texto.", "duration_seconds": 5},
        {"id": "FIN", "role": "closing", "visual_only": True, "script": "",
         "image": "FIN.png", "image_prompt": "Describe la cortinilla de cierre horizontal sin texto.", "duration_seconds": 2}]}


def example_json():
    return json.dumps(example(), ensure_ascii=False, indent=2)


def create_default_project(title):
    """Crea espacios visuales pendientes y un bloque central editable."""
    project = Project(title, clips=[])
    opening = Scene(id="INICIO", role="opening", visual_only=True, linked=False,
                    pending_image="INICIO.png", image_prompt=f"Cortinilla de apertura de {title}, horizontal 16:9 sin texto.")
    closing = Scene(id="FIN", role="closing", visual_only=True, linked=False,
                    pending_image="FIN.png", image_prompt=f"Cortinilla de cierre de {title}, horizontal 16:9 sin texto.")
    project.scenes.append(opening)
    append_scene(project, opening, CURTAIN_FRAMES)
    append_scene(project, project.add_scene())
    project.scenes.append(closing)
    append_scene(project, closing, CURTAIN_FRAMES)
    return project


def add_content_scene(project):
    """Inserta el contenido antes de la cortinilla final automática si está al final."""
    from video_studio.timeline import editor_clips
    closing = project.scenes[-1] if project.scenes and project.scenes[-1].role == "closing" else None
    tail = [c for c in project.clips or [] if closing and c.scene_id == closing.id]
    others = [c for c in editor_clips(project) if c.kind != "music" and c not in tail]
    if (len(tail) == 1 and tail[0].kind == "image" and tail[0].automatic
            and tail[0].start >= max((c.end for c in others), default=0)):
        from video_studio.timeline import sync_music_extent
        project.clips.remove(tail[0])
        project.scenes.pop()
        scene = project.add_scene()
        append_scene(project, scene)
        project.scenes.append(closing)
        tail[0].start += DEFAULT_FRAMES
        tail[0].end += DEFAULT_FRAMES
        project.clips.extend(tail)
        sync_music_extent(project)
        return scene
    scene = project.add_scene()
    append_scene(project, scene)
    return scene


def prompt():
    return ("Ayúdame a preparar un vídeo para Video Studio. Antes de crear el contenido, hazme las "
            "preguntas funcionales necesarias para entender qué quiero construir. Pregunta por el objetivo, "
            "el público, el tema, la duración y el estilo. Averigua qué imágenes y qué guion tengo ya, "
            "y qué partes necesito que prepares. Espera mis respuestas y aclara las dudas pendientes.\n\n"
            "Con esa información, organiza el guion en bloques ordenados. Escribe en script el texto exacto "
            "que se narrará. Asocia una imagen horizontal 16:9 sin texto añadido a cada bloque y "
            "describe la imagen en image_prompt. Prioriza las imágenes que aporte y genera las que hagan falta. "
            "Añade una cortinilla de apertura al principio y otra de cierre al final. Decide si conviene "
            "usar la misma imagen en ambas cortinillas o generar dos distintas, según el tema y el estilo del vídeo. "
            "Si corresponde, incorpora un logo validado según las instrucciones generales. "
            "Si usas la misma imagen, indica el mismo nombre de archivo en image para ambas. Cada una dura dos segundos, "
            "tiene visual_only true y script vacío. Usa role opening para la primera y closing para la última. "
            "Los bloques centrales usan role content y contienen imagen y texto narrado. "
            "Usa identificadores alfanuméricos únicos.\n\n"
            "Entrega un único ZIP descargable con AIDT_Video.json y todas las imágenes en la misma carpeta. "
            "El JSON debe ser válido, con version igual a 2, title y blocks en orden. Cada bloque requiere "
            "id, role, script e image. Incluye las imágenes de ambas cortinillas en el ZIP. "
            "Los nombres de archivo deben coincidir exactamente con image. "
            "duration_seconds es opcional y debe ser positivo. No incluyas comentarios en el JSON. "
            "Si no puedes generar imágenes o un ZIP, indícalo y entrega el JSON y los prompts de imagen "
            "para que pueda preparar el paquete.\n\n"
            "Ejemplo del formato esperado\n" + example_json() +
            "\n\nTema e instrucciones del vídeo\n[Escribe aquí tu tema o responde a las preguntas]")


def export_content(project):
    blocks = []
    for scene in project.scenes:
        image = Path(scene.image).name if scene.image else scene.pending_image or f"{scene.id}.png"
        block = {"id": scene.id, "role": scene.role, "script": scene.script, "image": image,
                 "image_prompt": scene.image_prompt or f"Imagen horizontal 16:9 sin texto para {scene.script}"}
        if scene.visual_only:
            block["visual_only"] = True
        clips = [clip for clip in project.clips or [] if clip.scene_id == scene.id and clip.kind == "image"]
        if clips:
            block["duration_seconds"] = (clips[0].end - clips[0].start) / FPS
        blocks.append(block)
    return {"version": 2, "title": project.title, "blocks": blocks}


def import_content(data, source_directory, target_directory):
    """Valida todo el contrato antes de copiar archivos al proyecto nuevo."""
    if not isinstance(data, dict) or type(data.get("version")) is not int or data["version"] != 2:
        raise ValueError("Versión de contrato incompatible")
    if not isinstance(data.get("title"), str) or not data["title"].strip():
        raise ValueError("Falta title")
    blocks = data.get("blocks")
    if not isinstance(blocks, list) or not blocks:
        raise ValueError("blocks debe contener al menos un bloque")
    root = Path(source_directory).resolve() if source_directory is not None else None
    prepared, ids = [], set()
    for block in blocks:
        if not isinstance(block, dict):
            raise ValueError("Bloque inválido")
        key, script, image = (block.get(field) for field in ("id", "script", "image"))
        visual_only = block.get("visual_only", False)
        role = block.get("role")
        if role not in ("content", "opening", "closing"):
            raise ValueError(f"Rol de bloque inválido en {key}")
        if type(visual_only) is not bool:
            raise ValueError(f"Tipo visual_only inválido en {key}")
        if not isinstance(key, str) or not re.fullmatch(r"[A-Za-z0-9]+", key) or key in ids:
            raise ValueError("Identificador de bloque inválido o repetido")
        if not isinstance(script, str) or (not visual_only and not script.strip()):
            raise ValueError(f"Falta script en {key}")
        if role != "content" and (not visual_only or script.strip()):
            raise ValueError(f"La cortinilla {key} debe ser visual y carecer de narración")
        if (not isinstance(image, str) or not image or Path(image).name != image or "\\" in image
                or Path(image).suffix.lower() not in IMAGE_EXTENSIONS):
            raise ValueError(f"Nombre de imagen inválido en {key}")
        path = (root / image).resolve() if root else None
        if path is not None and not path.is_relative_to(root):
            raise ValueError(f"Imagen fuera de la carpeta de importación en {key}")
        seconds = block.get("duration_seconds")
        if seconds is not None and (type(seconds) not in (int, float) or not 0 < seconds <= 86400):
            raise ValueError(f"Duración inválida en {key}")
        image_prompt = block.get("image_prompt", "")
        if not isinstance(image_prompt, str):
            raise ValueError(f"image_prompt inválido en {key}")
        default = CURTAIN_FRAMES if role != "content" else DEFAULT_FRAMES
        prepared.append((key, script, image, path, frames(seconds) if seconds is not None else default, image_prompt, visual_only, role))
        ids.add(key)
    project = Project(data["title"].strip(), clips=[])
    for key, script, image, path, duration, image_prompt, visual_only, role in prepared:
        scene = Scene(id=key, script=script, pending_image=image, image_prompt=image_prompt,
                      visual_only=visual_only, linked=not visual_only, role=role)
        project.scenes.append(scene)
        if path is not None and path.is_file():
            store_asset(target_directory, scene, "image", image, path.read_bytes())
        append_scene(project, scene, duration)
    return project
