"""Archivo portable de montaje y recursos temporales de una sesión local."""
from dataclasses import asdict
import json
import os
from pathlib import Path, PureWindowsPath
import re
import shutil
import stat
import tempfile
from uuid import uuid4
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile

from video_studio.project import Project, asset_path
from video_studio.render import RESOLUTIONS
from video_studio.timeline import editor_clips, initialize

FORMAT = "video-studio-project"
ARCHIVE_VERSION = 1
MAX_METADATA = 16 * 1024 * 1024


def project_filename(title):
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", title).strip(" .")
    name = name.encode("utf-8")[:180].decode("utf-8", errors="ignore").rstrip(" .")
    return (name or "Mi vídeo") + ".zip"


def default_project_directory():
    return Path.home() / "Documents" / "Video Studio"


def editor_state(project, selected=None, selected_ids=(), scale=70, resolution="720p"):
    if type(scale) is not int or not 1 <= scale <= 160:
        raise ValueError("Escala del montaje inválida")
    if not isinstance(selected_ids, (list, tuple)) or any(not isinstance(i, str) for i in selected_ids):
        raise ValueError("Selección de clips inválida")
    if selected is not None and not isinstance(selected, str):
        raise ValueError("Bloque seleccionado inválido")
    if not isinstance(resolution, str) or resolution not in RESOLUTIONS:
        raise ValueError("Resolución final inválida")
    scenes = {scene.id for scene in project.scenes}
    clips = {clip.id for clip in editor_clips(project)}
    return {"selected": selected if selected in scenes else None,
            "selected_ids": list(dict.fromkeys(i for i in selected_ids if i in clips)),
            "scale": scale, "resolution": resolution}


def snapshot(project, editor):
    return {"format": FORMAT, "archive_version": ARCHIVE_VERSION,
            "project": asdict(project), "editor": editor_state(project, **editor)}


def safe_reference(name):
    if (not isinstance(name, str) or not name or "\\" in name or "\x00" in name
            or PureWindowsPath(name).drive or any(part in ("", ".", "..") for part in name.split("/"))
            or name.casefold() == "project.json"):
        raise ValueError(f"Referencia de recurso inválida: {name}")
    return name


def references(project):
    names = [ref for scene in project.scenes for ref in (scene.image, scene.audio, scene.video) if ref]
    if project.music.get("file"):
        names.append(project.music["file"])
    names = {safe_reference(name) for name in names}
    if len({name.casefold() for name in names}) != len(names):
        raise ValueError("Referencias de recursos con nombres incompatibles")
    return sorted(names)


def source_assets(project, root):
    result = {}
    for name in references(project):
        path = asset_path(root, name)
        if not path.is_file() or path.stat().st_size == 0:
            raise ValueError(f"Falta el recurso {name}")
        result[name] = path
    return result


def write_archive(project, root, editor, target, overwrite=False):
    """Construye primero un ZIP completo y publica el resultado de forma atómica."""
    target = Path(target).expanduser().resolve()
    root = Path(root).resolve()
    if target.suffix.lower() != ".zip" or target.is_relative_to(root):
        raise ValueError("Elige un archivo ZIP fuera de la carpeta de trabajo temporal")
    default_directory = target.parent == default_project_directory().resolve()
    if not target.parent.is_dir() and not default_directory:
        raise ValueError("La carpeta de destino no existe")
    if target.exists() and not overwrite:
        raise FileExistsError(f"Ya existe {target.name}")
    assets = source_assets(project, root)
    metadata = json.dumps(snapshot(project, editor), ensure_ascii=False, indent=2).encode()
    if len(metadata) > MAX_METADATA:
        raise ValueError("El JSON del proyecto es demasiado grande")
    if default_directory:
        target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=target.parent, suffix=".zip", delete=False) as stream:
        temporary = Path(stream.name)
    try:
        with ZipFile(temporary, "w", compression=ZIP_DEFLATED, compresslevel=1) as archive:
            archive.writestr("project.json", metadata)
            for name, path in assets.items():
                archive.write(path, name)
        if overwrite:
            temporary.replace(target)
        else:
            os.link(temporary, target)
    finally:
        temporary.unlink(missing_ok=True)
    return target


def new_root(parent):
    root = Path(parent) / uuid4().hex
    root.mkdir(parents=True)
    return root


def read_archive(source, parent):
    """Abre un ZIP completo sin extraer archivos que no formen parte del montaje."""
    root = None
    try:
        with ZipFile(source) as archive:
            entries = {}
            for entry in archive.infolist():
                name = entry.orig_filename
                if name != "project.json":
                    safe_reference(name)
                mode = stat.S_IFMT(entry.external_attr >> 16)
                if (entry.is_dir() or mode not in (0, stat.S_IFREG) or entry.flag_bits & 1
                        or name.casefold() in entries):
                    raise ValueError("El ZIP contiene entradas inseguras o duplicadas")
                entries[name.casefold()] = entry
            metadata = entries.get("project.json")
            if not metadata or metadata.filename != "project.json" or metadata.file_size > MAX_METADATA:
                raise ValueError("El ZIP no contiene un JSON de proyecto válido")
            data = json.loads(archive.read(metadata))
            if not isinstance(data, dict) or data.get("format") != FORMAT or data.get("archive_version") != ARCHIVE_VERSION:
                raise ValueError("Formato de proyecto incompatible. Para un ZIP de contenido usa Crear vídeo desde imágenes y guion.")
            project = Project.from_data(data["project"])
            editor = editor_state(project, **data["editor"])
            expected = references(project)
            if set(entries) != {"project.json", *(name.casefold() for name in expected)}:
                raise ValueError("El ZIP contiene recursos ausentes o ajenos al montaje")
            for name in expected:
                entry = entries[name.casefold()]
                if entry.filename != name or entry.file_size == 0:
                    raise ValueError(f"Recurso inválido: {name}")
            if sum(entries[name.casefold()].file_size for name in expected) > shutil.disk_usage(parent).free:
                raise ValueError("No hay espacio suficiente para abrir los recursos del proyecto")
            root = new_root(parent)
            for name in expected:
                destination = asset_path(root, name)
                destination.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(entries[name.casefold()]) as stream, destination.open("xb") as output:
                    shutil.copyfileobj(stream, output)
            initialize(project, root)
            project.save(root, editor)
            return project, root, editor
    except (BadZipFile, RuntimeError, NotImplementedError, KeyError, TypeError, UnicodeError) as exc:
        raise ValueError(f"No se pudo abrir el proyecto ZIP: {exc}") from exc
    finally:
        if root is not None and not (root / "project.json").is_file():
            shutil.rmtree(root)


def copy_legacy(source, parent, ffprobe="ffprobe"):
    """Recupera un proyecto anterior a partir de su JSON sin alterar su carpeta."""
    source = Path(source).expanduser().resolve()
    if source.is_dir():
        source = source / "project.json"
    data = json.loads(source.read_text(encoding="utf-8"))
    project = Project.from_data(data)
    assets = source_assets(project, source.parent)
    root = new_root(parent)
    try:
        for name, path in assets.items():
            destination = asset_path(root, name)
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, destination)
        initialize(project, root, ffprobe)
        default = {"selected": project.scenes[0].id if project.scenes else None}
        editor = editor_state(project, **data.get("editor", default))
        project.save(root, editor)
        return project, root, editor
    except Exception:
        shutil.rmtree(root)
        raise


class SessionWorkspace:
    """Solo es propietaria de las raíces nuevas, nunca de carpetas del usuario."""

    def __init__(self):
        self._temporary = tempfile.TemporaryDirectory(prefix="video-studio-")
        self.path = Path(self._temporary.name).resolve()

    def release(self, root):
        if root is not None:
            root = Path(root).resolve()
            if root.parent != self.path:
                raise ValueError("La carpeta no pertenece a la sesión")
            if root.exists():
                shutil.rmtree(root)

    def close(self):
        self._temporary.cleanup()
