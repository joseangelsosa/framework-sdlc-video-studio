"""Proyectos y materiales administrados por Video Studio."""
from dataclasses import asdict, dataclass, field
import hashlib
import json
from pathlib import Path
import tempfile
from uuid import uuid4


def identifier():
    return uuid4().hex


@dataclass
class Scene:
    id: str = field(default_factory=identifier)
    script: str = ""
    image: str = ""
    audio: str = ""
    narration: dict = field(default_factory=dict)


@dataclass
class Project:
    title: str
    scenes: list[Scene] = field(default_factory=list)
    version: int = 1

    def add_scene(self):
        scene = Scene()
        self.scenes.append(scene)
        return scene

    def move(self, scene_id, offset):
        index = next(i for i, scene in enumerate(self.scenes) if scene.id == scene_id)
        destination = index + offset
        if 0 <= destination < len(self.scenes):
            self.scenes.insert(destination, self.scenes.pop(index))

    def save(self, directory):
        root = Path(directory)
        root.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=root, delete=False) as f:
            temporary = Path(f.name)
            json.dump(asdict(self), f, ensure_ascii=False, indent=2)
        try:
            temporary.replace(root / "project.json")
        finally:
            temporary.unlink(missing_ok=True)

    @classmethod
    def load(cls, directory):
        data = json.loads((Path(directory) / "project.json").read_text(encoding="utf-8"))
        if data.get("version") != 1:
            raise ValueError("Versión de proyecto incompatible")
        scenes = [Scene(**item) for item in data["scenes"]]
        ids = [scene.id for scene in scenes]
        if len(set(ids)) != len(ids) or any(not value or not value.isalnum() for value in ids):
            raise ValueError("Identificadores de escena inválidos")
        return cls(title=data["title"], scenes=scenes)


def asset_path(directory, reference):
    """Resuelve referencias dentro del proyecto, incluidos enlaces simbólicos."""
    root = Path(directory).resolve()
    path = (root / reference).resolve()
    if not path.is_relative_to(root):
        raise ValueError("La referencia está fuera del proyecto")
    return path


def store_asset(directory, scene, kind, filename, content):
    allowed = {"image": {".png", ".jpg", ".jpeg", ".webp"},
               "audio": {".wav", ".mp3", ".m4a", ".flac", ".ogg"}}
    suffix = Path(filename).suffix.lower()
    if kind not in allowed or suffix not in allowed[kind] or not content:
        raise ValueError("Formato no admitido o archivo vacío")
    relative = Path("assets") / (identifier() + suffix)
    destination = asset_path(directory, str(relative))
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(content)
    setattr(scene, kind, relative.as_posix())
    if kind == "audio":
        scene.narration = {}
    return destination


def image_signature(path):
    with path.open("rb") as stream:
        header = stream.read(12)
    return (header.startswith(b"\x89PNG\r\n\x1a\n") or
            header.startswith(b"\xff\xd8\xff") or
            (header[:4] == b"RIFF" and header[8:12] == b"WEBP"))


def validate(project, directory):
    errors = []
    if not project.title.strip():
        errors.append("Falta el título")
    if not project.scenes:
        errors.append("El proyecto no tiene escenas")
    for index, scene in enumerate(project.scenes, 1):
        if not scene.script.strip():
            errors.append(f"Escena {index}: falta el guion")
        expected = scene.narration.get("text_sha256")
        if expected and expected != hashlib.sha256(scene.script.encode()).hexdigest():
            errors.append(f"Escena {index}: el guion cambió después de generar la narración")
        for kind, extensions in (("image", {".png", ".jpg", ".jpeg", ".webp"}),
                                 ("audio", {".wav", ".mp3", ".m4a", ".flac", ".ogg"})):
            label = "imagen" if kind == "image" else "audio"
            reference = getattr(scene, kind)
            if not reference:
                errors.append(f"Escena {index}: falta {label}")
                continue
            try:
                path = asset_path(directory, reference)
                if not path.is_file() or path.stat().st_size == 0:
                    errors.append(f"Escena {index}: {label} ausente o vacío")
                elif path.suffix.lower() not in extensions or (kind == "image" and not image_signature(path)):
                    errors.append(f"Escena {index}: formato de {label} incompatible")
            except (OSError, ValueError):
                errors.append(f"Escena {index}: referencia de {label} inválida")
    return errors


def exchange(project):
    return {
        "version": 1, "project": project.title,
        "scenes": [{"id": scene.id, "script": scene.script,
                    "script_prompt": f"Redacta el guion de la escena {index} del proyecto «{project.title}». Conserva el identificador de escena.",
                    "image_prompt": f"Ilustración para esta escena: {scene.script}. Composición horizontal 16:9, sin texto incrustado.",
                    "image_required": ["scene_id", "image_file"],
                    "script_required": ["scene_id", "script"]}
                   for index, scene in enumerate(project.scenes, 1)],
    }
