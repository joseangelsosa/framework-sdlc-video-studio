"""Importación de paquetes ZIP de contenido sin extraer rutas del archivo."""
from io import BytesIO
import json
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import shutil
import stat
import unicodedata
from uuid import uuid4
from zipfile import BadZipFile, ZipFile

from video_studio.content import import_content
from video_studio.project import store_asset

MIB = 1024 * 1024
MAX_ZIP = 100 * MIB
MAX_TOTAL = 250 * MIB
MAX_IMAGE = 25 * MIB
MAX_JSON = 2 * MIB
MAX_ENTRIES = 500


def _image_matches(name, data):
    suffix = Path(name).suffix.lower()
    if suffix == ".png":
        return data.startswith(b"\x89PNG\r\n\x1a\n")
    if suffix in (".jpg", ".jpeg"):
        return data.startswith(b"\xff\xd8\xff")
    if suffix == ".webp":
        return data[:4] == b"RIFF" and data[8:12] == b"WEBP"
    return False


def read_package(data):
    """Devuelve el contrato validado y sus imágenes en memoria."""
    if len(data) > MAX_ZIP:
        raise ValueError("El ZIP supera el límite de 100 MiB")
    try:
        with ZipFile(BytesIO(data)) as archive:
            entries = archive.infolist()
            if len(entries) > MAX_ENTRIES or sum(e.file_size for e in entries) > MAX_TOTAL:
                raise ValueError("El ZIP supera el límite de entradas o de tamaño descomprimido")
            files, seen = {}, set()
            for entry in entries:
                name = entry.orig_filename
                clean = name[:-1] if name.endswith("/") else name
                parts = clean.split("/")
                mode = entry.external_attr >> 16
                file_type = stat.S_IFMT(mode)
                if (not clean or "\\" in name or "\x00" in name or PureWindowsPath(name).drive
                        or any(part in ("", ".", "..") for part in parts)
                        or file_type not in (0, stat.S_IFREG, stat.S_IFDIR)
                        or entry.flag_bits & 1):
                    raise ValueError("El ZIP contiene rutas inseguras, enlaces o archivos cifrados")
                key = clean.casefold()
                if key in seen:
                    raise ValueError("El ZIP contiene nombres duplicados")
                seen.add(key)
                if not entry.is_dir() and "__MACOSX" not in parts and parts[-1] != ".DS_Store":
                    files[clean] = entry
            contracts = [name for name in files if PurePosixPath(name).suffix.lower() == ".json"]
            if len(contracts) != 1:
                raise ValueError("El ZIP debe contener exactamente un contrato JSON")
            contract_name = contracts[0]
            contract_entry = files[contract_name]
            if contract_entry.file_size > MAX_JSON:
                raise ValueError("El contrato JSON supera el límite de 2 MiB")
            contract = json.loads(archive.read(contract_entry).decode("utf-8-sig"))
            # Valida el contrato completo antes de utilizar nombres proporcionados por él.
            project = import_content(contract, None, None)
            parent = PurePosixPath(contract_name).parent
            images, cache, referenced_size = {}, {}, 0
            for scene in project.scenes:
                name = scene.pending_image
                member = str(parent / name)
                if member not in files:
                    raise ValueError(f"Falta la imagen {name} del bloque {scene.id}")
                entry = files[member]
                if entry.file_size > MAX_IMAGE:
                    raise ValueError(f"La imagen {name} supera el límite de 25 MiB")
                referenced_size += entry.file_size
                if referenced_size > MAX_TOTAL:
                    raise ValueError("Las imágenes referenciadas superan el límite de 250 MiB")
                if member not in cache:
                    cache[member] = archive.read(entry)
                image = cache[member]
                if not _image_matches(name, image):
                    raise ValueError(f"El archivo {name} no coincide con su formato de imagen")
                images[scene.id] = (name, image)
            return project, images
    except (BadZipFile, UnicodeError, json.JSONDecodeError, NotImplementedError, RuntimeError) as exc:
        raise ValueError(f"No se pudo leer el ZIP o su JSON · {exc}") from exc


def create_from_package(data, parent_directory):
    project, images = read_package(data)
    parent = Path(parent_directory)
    parent.mkdir(parents=True, exist_ok=True)
    ascii_title = unicodedata.normalize("NFKD", project.title).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", ascii_title).strip("-").lower()[:60] or "video"
    while True:
        root = parent / f"{slug}-{uuid4().hex[:8]}"
        try:
            root.mkdir()
            break
        except FileExistsError:
            continue
    try:
        for scene in project.scenes:
            name, image = images[scene.id]
            store_asset(root, scene, "image", name, image)
        project.save(root)
    except Exception:
        shutil.rmtree(root)
        raise
    return project, root
