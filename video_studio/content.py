"""Contrato de contenido para herramientas externas y su importación."""
import json
from pathlib import Path
import re

from video_studio.project import Project, Scene, store_asset
from video_studio.timeline import append_scene, frames, DEFAULT_FRAMES

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}


def example():
    return {"version": 1, "title": "Mi vídeo", "blocks": [
        {"id": "B001", "script": "Texto que se narrará en el primer corte.",
         "image": "B001.png", "image_prompt": "Describe la primera imagen horizontal sin texto.", "duration_seconds": 5},
        {"id": "B002", "script": "Texto que se narrará en el segundo corte.",
         "image": "B002.png", "image_prompt": "Describe la segunda imagen horizontal sin texto.", "duration_seconds": 5}]}


def prompt():
    return ("Prepara el contenido de un vídeo a partir del tema y las instrucciones que añadiré al final. "
            "Divide el guion en bloques ordenados, cada uno con una idea y una imagen horizontal 16:9. "
            "Escribe el texto exacto que se narrará en script. Genera una imagen por bloque sin texto incrustado "
            "y entrégala con el nombre indicado en image. Usa identificadores alfanuméricos únicos. "
            "Entrega un archivo JSON válido con version igual a 1, title y blocks en el orden de montaje. "
            "Cada bloque requiere id, script e image. Incluye image_prompt con una descripción visual detallada. "
            "duration_seconds es opcional y debe ser positivo. "
            "No incluyas comentarios en el JSON. Entrega un único archivo ZIP con el JSON llamado "
            "AIDT_Video.json y todas las imágenes en la misma carpeta. Los nombres deben coincidir exactamente "
            "con image en cada bloque. Si no puedes generar imágenes o un ZIP, indícalo y entrega el JSON "
            "y los prompts de imagen para que pueda preparar el paquete.\n\n"
            "Ejemplo del formato esperado\n" + json.dumps(example(), ensure_ascii=False, indent=2) +
            "\n\nTema e instrucciones del vídeo\n[Escribe aquí tu tema, público y duración deseada]")


def export_content(project):
    blocks = []
    for scene in project.scenes:
        image = Path(scene.image).name if scene.image else scene.pending_image or f"{scene.id}.png"
        block = {"id": scene.id, "script": scene.script, "image": image,
                 "image_prompt": scene.image_prompt or f"Imagen horizontal 16:9 sin texto para {scene.script}"}
        clips = [clip for clip in project.clips or [] if clip.scene_id == scene.id and clip.kind == "image"]
        if clips:
            block["duration_seconds"] = (clips[0].end - clips[0].start) / 30
        blocks.append(block)
    return {"version": 1, "title": project.title, "blocks": blocks}


def import_content(data, source_directory, target_directory):
    """Valida todo el contrato antes de copiar archivos al proyecto nuevo."""
    if not isinstance(data, dict) or type(data.get("version")) is not int or data["version"] != 1:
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
        if not isinstance(key, str) or not re.fullmatch(r"[A-Za-z0-9]+", key) or key in ids:
            raise ValueError("Identificador de bloque inválido o repetido")
        if not isinstance(script, str) or not script.strip():
            raise ValueError(f"Falta script en {key}")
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
        prepared.append((key, script, image, path, frames(seconds) if seconds is not None else DEFAULT_FRAMES, image_prompt))
        ids.add(key)
    project = Project(data["title"].strip(), clips=[])
    for key, script, image, path, duration, image_prompt in prepared:
        scene = Scene(id=key, script=script, pending_image=image, image_prompt=image_prompt)
        project.scenes.append(scene)
        if path is not None and path.is_file():
            store_asset(target_directory, scene, "image", image, path.read_bytes())
        append_scene(project, scene, duration)
    return project
