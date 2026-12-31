"""Proyectos y materiales administrados por Video Studio."""
from dataclasses import asdict, dataclass, field
import hashlib
import json
from pathlib import Path
import tempfile
from uuid import uuid4

from video_studio.timeline import Clip
from video_studio.fade_colors import valid_color


def identifier():
    return uuid4().hex


@dataclass
class Scene:
    id: str = field(default_factory=identifier)
    script: str = ""
    image: str = ""
    audio: str = ""
    narration: dict = field(default_factory=dict)
    pending_image: str = ""
    image_prompt: str = ""
    voice_settings: dict = field(default_factory=dict)
    linked: bool = True
    visual_only: bool = False
    subtitle_cues: list[dict] | None = None
    role: str = "content"
    video: str = ""
    video_has_audio: bool = False
    split_fragment: bool = False
    narration_target_frames: int = 0
    subtitle_extensions: dict[str, int] = field(default_factory=dict)
    subtitle_breaks: dict[str, str] = field(default_factory=dict)
    subtitle_positions: dict[str, dict] = field(default_factory=dict)


@dataclass
class Project:
    title: str
    scenes: list[Scene] = field(default_factory=list)
    version: int = 2
    clips: list[Clip] | None = None
    narration_defaults: dict = field(default_factory=dict)
    playhead_frame: int = 0
    music: dict = field(default_factory=dict)
    voice_volume: float = 1.0
    music_volume: float = 0.2
    block_links: list[list[str]] = field(default_factory=list)
    video_start: int = 0
    video_end: int | None = None
    video_auto: bool | None = None
    start_color: str = "black"
    end_color: str = "black"
    subtitles_enabled: bool = True
    subtitle_size: float = 4.5
    subtitle_color: str = "white"
    subtitle_opacity: float = 0.68
    pronunciations: dict[str, str] = field(default_factory=dict)
    music_enabled: bool = True
    video_volume: float = 1.0
    video_enabled: bool = True
    dissolves: dict[str, bool] = field(default_factory=dict)
    video_audio_controls: dict[str, dict] = field(default_factory=dict)

    def add_scene(self):
        scene = Scene()
        self.scenes.append(scene)
        return scene

    def move(self, scene_id, offset):
        index = next(i for i, scene in enumerate(self.scenes) if scene.id == scene_id)
        destination = index + offset
        if 0 <= destination < len(self.scenes):
            self.scenes.insert(destination, self.scenes.pop(index))

    def save(self, directory, editor=None):
        root = Path(directory)
        root.mkdir(parents=True, exist_ok=True)
        existing = root / "project.json"
        if self.version == 2 and existing.exists():
            previous = json.loads(existing.read_text(encoding="utf-8"))
            if previous.get("version") == 1:
                try:
                    with (root / "project.v1.backup.json").open("xb") as backup:
                        backup.write(existing.read_bytes())
                except FileExistsError:
                    pass
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=root, delete=False) as f:
            temporary = Path(f.name)
            data = asdict(self)
            if editor is not None:
                data["editor"] = editor
            json.dump(data, f, ensure_ascii=False, indent=2)
        try:
            temporary.replace(root / "project.json")
        finally:
            temporary.unlink(missing_ok=True)

    @classmethod
    def load(cls, directory):
        return cls.from_data(json.loads((Path(directory) / "project.json").read_text(encoding="utf-8")))

    @classmethod
    def from_data(cls, data):
        if not isinstance(data, dict):
            raise ValueError("El JSON no contiene un proyecto")
        version = data.get("version")
        if type(version) is not int or version not in (1, 2):
            raise ValueError("Versión de proyecto incompatible")
        if not isinstance(data.get("title"), str) or not isinstance(data.get("scenes"), list):
            raise ValueError("Título o escenas de proyecto inválidos")
        scenes = [Scene(**item) for item in data["scenes"]]
        if any(not all(isinstance(value, str) for value in (scene.id, scene.script, scene.image, scene.audio,
                     scene.pending_image, scene.image_prompt)) or not isinstance(scene.narration, dict)
               or not isinstance(scene.voice_settings, dict) or type(scene.linked) is not bool for scene in scenes):
            raise ValueError("Datos de escena inválidos")
        if any(not isinstance(s.subtitle_extensions, dict) or not isinstance(s.subtitle_breaks, dict)
               or any(not k.isdigit() or type(v) is not int or v < 0 for k, v in s.subtitle_extensions.items())
               or any(not k.isdigit() or v not in ("", " ") for k, v in s.subtitle_breaks.items())
               or not isinstance(s.subtitle_positions, dict)
               or any(not k.isdigit() or not isinstance(v, dict) or type(v.get("offset")) is not int
                      or type(v.get("duration")) is not int or v["duration"] < 1
                      for k, v in s.subtitle_positions.items())
               for s in scenes):
            raise ValueError("Metadatos de subtítulos inválidos")
        if any(type(scene.narration_target_frames) is not int or scene.narration_target_frames < 0 for scene in scenes):
            raise ValueError("Duración de narración inválida")
        if any(type(scene.visual_only) is not bool for scene in scenes):
            raise ValueError("Tipo de bloque visual inválido")
        if any(scene.role not in ("content", "opening", "closing") or
               (scene.role != "content" and (not scene.visual_only or scene.script.strip()))
               for scene in scenes):
            raise ValueError("Rol de bloque inválido")
        ids = [scene.id for scene in scenes]
        if len(set(ids)) != len(ids) or any(not value or not value.isalnum() for value in ids):
            raise ValueError("Identificadores de escena inválidos")
        clips = None if data.get("clips") is None else [Clip(**item) for item in data["clips"]]
        project = cls(title=data["title"], scenes=scenes, version=version, clips=clips,
                      narration_defaults=data.get("narration_defaults", {}),
                      playhead_frame=data.get("playhead_frame", 0), music=data.get("music", {}),
                      voice_volume=data.get("voice_volume", 1.0), music_volume=data.get("music_volume", 0.2),
                      block_links=data.get("block_links", []), video_start=data.get("video_start", 0),
                      video_end=data.get("video_end"), video_auto=data.get("video_auto"),
                      start_color=data.get("start_color", "black"), end_color=data.get("end_color", "black"))
        project.subtitles_enabled = data.get("subtitles_enabled", True)
        project.music_enabled = data.get("music_enabled", True)
        project.video_volume = data.get("video_volume", 1.0)
        project.video_enabled = data.get("video_enabled", True)
        project.dissolves = data.get("dissolves", {})
        project.video_audio_controls = data.get("video_audio_controls", {})
        if (type(project.video_enabled) is not bool or type(project.video_volume) not in (int, float)
                or not 0 <= project.video_volume <= 1 or not isinstance(project.dissolves, dict)
                or any(not isinstance(k, str) or type(v) is not bool for k, v in project.dissolves.items())
                or not isinstance(project.video_audio_controls, dict)
                or any(not isinstance(v, dict) or type(v.get("enabled", True)) is not bool
                       or type(v.get("volume", 1)) not in (int, float) or not 0 <= v.get("volume", 1) <= 1
                       for v in project.video_audio_controls.values())):
            raise ValueError("Configuración de vídeo inválida")
        from video_studio.pronunciation import validate_map
        project.pronunciations = validate_map(data.get("pronunciations", {}))
        project.subtitle_size = data.get("subtitle_size", 4.5)
        project.subtitle_color = data.get("subtitle_color", "white")
        project.subtitle_opacity = data.get("subtitle_opacity", 0.68)
        if (type(project.subtitles_enabled) is not bool or type(project.subtitle_size) not in (int, float)
                or not 2 <= project.subtitle_size <= 8 or project.subtitle_color not in ("white", "black")
                or type(project.subtitle_opacity) not in (int, float) or not 0 <= project.subtitle_opacity <= 1):
            raise ValueError("Configuración de subtítulos inválida")
        if not valid_color(project.start_color) or not valid_color(project.end_color):
            raise ValueError("Color de fundido inválido")
        if (type(project.music_enabled) is not bool or not isinstance(project.music, dict)
                or not isinstance(project.narration_defaults, dict)
                or any(type(v) not in (int, float) or not 0 <= v <= 1
                for v in (project.voice_volume, project.music_volume))):
            raise ValueError("Configuración de música o volumen inválida")
        from .narration import valid_voice_defaults
        if not valid_voice_defaults(project.narration_defaults):
            raise ValueError("Configuración de voz inválida")
        if project.video_auto is not None and type(project.video_auto) is not bool:
            raise ValueError("Modo de marcas inválido")
        if (type(project.video_start) is not int or project.video_start < 0 or
                (project.video_end is not None and (type(project.video_end) is not int or project.video_end <= project.video_start))):
            raise ValueError("Intervalo de vídeo inválido")
        if type(project.playhead_frame) is not int or project.playhead_frame < 0:
            raise ValueError("Marca temporal inválida")
        if clips is not None:
            from video_studio.timeline import validate_clips
            from video_studio.ripple import validate_links
            validate_clips(project)
            validate_links(project)
        from video_studio.subtitles import scene_cues
        for scene in scenes:
            if scene.subtitle_cues is not None:
                try:
                    if not isinstance(scene.subtitle_cues, list):
                        raise ValueError("Lista de subtítulos inválida")
                    scene_cues(scene, clips or [])
                except (TypeError, KeyError) as exc:
                    raise ValueError("Formato de subtítulos inválido") from exc
        return project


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
    if kind == "image":
        scene.pending_image = ""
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
    if not project.scenes and not project.clips:
        errors.append("El proyecto no tiene escenas")
    for index, scene in enumerate(project.scenes, 1):
        kinds = ({"image", "audio"} if project.clips is None else
                 {c.kind for c in project.clips if c.scene_id == scene.id})
        if not kinds:
            continue
        if not scene.visual_only and not scene.script.strip():
            errors.append(f"Escena {index}: falta el guion")
        expected = scene.narration.get("text_sha256")
        if expected and expected != hashlib.sha256(scene.script.encode()).hexdigest():
            errors.append(f"Escena {index}: el guion cambió después de generar la narración")
        from video_studio.narration import narration_status, text_is_current
        if expected and expected == hashlib.sha256(scene.script.encode()).hexdigest() and not text_is_current(scene, project.pronunciations):
            errors.append(f"Escena {index}: la narración necesita regenerarse")
        if ("audio" in kinds and scene.audio and scene.narration.get("voice")
                and text_is_current(scene, project.pronunciations)
                and narration_status(scene, project.narration_defaults, project.pronunciations) == "Desactualizada"):
            errors.append(f"Escena {index}: la voz de la narración está desactualizada")
        if "video" in kinds or "video_audio" in kinds:
            try:
                path = asset_path(directory, scene.video)
                if not scene.video or not path.is_file() or not path.stat().st_size:
                    errors.append(f"Escena {index}: vídeo ausente")
            except (OSError, ValueError):
                errors.append(f"Escena {index}: referencia de vídeo inválida")
        for kind, extensions in (("image", {".png", ".jpg", ".jpeg", ".webp"}),
                                 ("audio", {".wav", ".mp3", ".m4a", ".flac", ".ogg"})):
            if kind not in kinds:
                continue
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
