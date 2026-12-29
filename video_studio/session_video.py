"""Contrato e importación de sesiones de vídeo preparadas por una IA externa."""
import json
from pathlib import Path, PureWindowsPath
import re
import shutil
import stat
from uuid import uuid4
from zipfile import BadZipFile, ZipFile

from video_studio.narration import DEFAULT_SPEED, VOICES
from video_studio.package_import import MIB, image_matches
from video_studio.project import Project, Scene, store_asset
from video_studio.timeline import Clip, FPS, frames, validate_clips
from video_studio.video_clips import inspect_video
from video_studio.video_preparation import compatible_original, VIDEO_EXTENSIONS
from video_studio.session_visuals import visual_reference, capture_frame
from video_studio.prompt_profiles import instructions

MAX_SESSION_ZIP = 1024 * MIB
MAX_SESSION_TOTAL = 2 * 1024 * MIB
CONTRACT = "session.json"


def example():
    return {
        "version": 1, "type": "video_session", "title": "Resumen de la sesión",
        "source_video": "sesion.mp4", "source_language": "en-US", "output_language": "es",
        "opening": {"image": "INICIO.png", "duration_seconds": 2},
        "closing": {"image": "FIN.png", "duration_seconds": 2},
        "segments": [
            {"start_seconds": 12, "end_seconds": 18, "audio": "script",
             "script": "Introducción traducida al idioma de salida."},
            {"start_seconds": 35, "end_seconds": 42, "audio": "script",
             "script": "Explicación traducida de la demostración."}
        ]
    }


def prompt():
    texts = instructions()
    return (texts["session_legacy"] + "\n\n" + texts["visual_guidance"] + "\n\n"
            + json.dumps(example(), ensure_ascii=False, indent=2))


def metadata_example(source_id, source_frames):
    data = example()
    data["version"] = 2
    del data["source_video"]
    data.update(source_id=source_id, source_frames=source_frames)
    return data


def metadata_prompt(source_id, source_frames):
    texts = instructions()
    return (texts["session_metadata"] + "\n\n" + texts["visual_guidance"] + "\n\nEjemplo de contrato\n"
            + json.dumps(metadata_example(source_id, source_frames), ensure_ascii=False, indent=2))


def mixed_example(source_id, source_frames, visual_policy="original"):
    data = metadata_example(source_id, source_frames)
    data["version"] = 3
    for segment in data["segments"]:
        segment["visual"] = {"kind": "video"}
    if visual_policy == "generated" and data["segments"]:
        data["segments"][0]["visual"] = {"kind": "image", "image": "ILUSTRACION_01.png"}
    return data


def mixed_prompt(source_id, source_frames, visual_policy="original"):
    texts = instructions()
    return (texts["session_mixed"] + "\n\n" + texts["visual_guidance"] +
            "\n\nContrato de intercambio: entrega un ZIP con session.json, INICIO.png, FIN.png y las imágenes "
            "referenciadas. No incluyas audio ni vídeo. Usa version 3 y conserva source_id y source_frames "
            "del ejemplo. Los intervalos usan segundos de la grabación original con fin exclusivo.\n\n"
            + json.dumps(mixed_example(source_id, source_frames, visual_policy), ensure_ascii=False, indent=2))


def language_group(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-zA-Z]{2,3}(?:-[a-zA-Z]{2})?", value):
        raise ValueError("Código de idioma inválido")
    return value.lower().split("-")[0]


def validate_contract(data):
    if (not isinstance(data, dict) or type(data.get("version")) is not int
            or data["version"] not in (1, 2, 3) or data.get("type") != "video_session"):
        raise ValueError("Contrato de sesión incompatible")
    if not isinstance(data.get("title"), str) or not data["title"].strip():
        raise ValueError("Falta el título")
    source = language_group(data.get("source_language"))
    output = language_group(data.get("output_language"))
    if data["output_language"] not in VOICES:
        raise ValueError("Idioma de voz no disponible. Usa es, en-US o en-GB")
    def filename(value, extensions):
        if (not isinstance(value, str) or not value or Path(value).name != value
                or "\\" in value or PureWindowsPath(value).drive or Path(value).suffix.lower() not in extensions):
            raise ValueError("Nombre de recurso inválido")
    if data["version"] == 1:
        filename(data.get("source_video"), VIDEO_EXTENSIONS)
    elif (not isinstance(data.get("source_id"), str) or not re.fullmatch(r"[a-f0-9]{32}", data["source_id"])
          or type(data.get("source_frames")) is not int or not 0 < data["source_frames"] <= 86400 * FPS):
        raise ValueError("Identificador o duración de preparación inválidos")
    for key in ("opening", "closing"):
        curtain = data.get(key)
        if not isinstance(curtain, dict):
            raise ValueError("Falta una cortinilla")
        filename(curtain.get("image"), {".png", ".jpg", ".jpeg", ".webp"})
        seconds = curtain.get("duration_seconds")
        if type(seconds) not in (int, float) or not 0 < seconds <= 60:
            raise ValueError("Duración de cortinilla inválida")
    segments = data.get("segments")
    if not isinstance(segments, list) or not 1 <= len(segments) <= 500:
        raise ValueError("La sesión debe contener entre 1 y 500 fragmentos")
    for segment in segments:
        if not isinstance(segment, dict):
            raise ValueError("Fragmento inválido")
        start, end = segment.get("start_seconds"), segment.get("end_seconds")
        if (type(start) not in (int, float) or type(end) not in (int, float)
                or not 0 <= start < end <= 86400):
            raise ValueError("Intervalo de origen inválido")
        mode, script = segment.get("audio"), segment.get("script")
        if mode not in ("original", "script") or not isinstance(script, str):
            raise ValueError("Fuente de audio inválida")
        if mode == "original" and source != output:
            raise ValueError("El audio original requiere idiomas coincidentes")
        if not script.strip():
            raise ValueError("Falta el guion de un fragmento")
        if data["version"] == 3:
            visual_reference(segment, data["source_frames"])
    return data


def create_from_session(data, parent_directory, ffprobe="ffprobe", original_video=None, source_id=None, ffmpeg="ffmpeg"):
    """Valida el ZIP y copia cada recurso una sola vez al proyecto de trabajo."""
    from io import BytesIO
    source_file = BytesIO(data) if isinstance(data, bytes) else Path(data)
    size = len(data) if isinstance(data, bytes) else source_file.stat().st_size
    if size > MAX_SESSION_ZIP:
        raise ValueError("El ZIP supera 1024 MiB")
    root = None
    try:
        with ZipFile(source_file) as archive:
            entries = archive.infolist()
            if len(entries) > 510 or sum(e.file_size for e in entries) > MAX_SESSION_TOTAL:
                raise ValueError("El ZIP supera el límite de entradas o tamaño descomprimido")
            files = {}
            seen = set()
            for entry in entries:
                name = entry.orig_filename
                if (not name or "/" in name or "\\" in name or "\x00" in name
                        or name in (".", "..") or PureWindowsPath(name).drive
                        or entry.flag_bits & 1 or stat.S_IFMT(entry.external_attr >> 16) not in (0, stat.S_IFREG)):
                    raise ValueError("El ZIP contiene rutas inseguras o archivos cifrados")
                if name.casefold() in seen:
                    raise ValueError("El ZIP contiene nombres duplicados")
                seen.add(name.casefold())
                files[name] = entry
            if CONTRACT not in files or files[CONTRACT].file_size > 2 * MIB:
                raise ValueError("Falta session.json o supera 2 MiB")
            contract = validate_contract(json.loads(archive.read(CONTRACT).decode("utf-8-sig")))
            metadata_only = contract["version"] >= 2
            if metadata_only:
                if original_video is None or not source_id or contract["source_id"] != source_id:
                    raise ValueError("El ZIP no corresponde al original preparado en este modal")
                original = Path(original_video)
                if original.suffix.lower() not in VIDEO_EXTENSIONS or not original.is_file():
                    raise ValueError("El original conservado no es válido")
                expected_frames = contract["source_frames"]
                available, has_audio = inspect_video(original, ffprobe)
                if available != expected_frames:
                    raise ValueError("La duración no coincide con la preparación")
                names = [contract["opening"]["image"], contract["closing"]["image"]]
                if contract["version"] == 3:
                    names += [s["visual"]["image"] for s in contract["segments"] if s["visual"]["kind"] == "image"]
                if set(files) != {CONTRACT, *names}:
                    raise ValueError("El ZIP debe contener solo session.json y las imágenes referenciadas")
            else:
                video_name = contract["source_video"]
                names = [video_name, contract["opening"]["image"], contract["closing"]["image"]]
            for name in names:
                if name not in files or not files[name].file_size:
                    raise ValueError(f"Falta el recurso {name}")
            images = {}
            for name in names if metadata_only else names[1:]:
                if files[name].file_size > 25 * MIB:
                    raise ValueError(f"La imagen {name} supera 25 MiB")
                images[name] = archive.read(name)
                if not image_matches(name, images[name]):
                    raise ValueError(f"Formato de imagen inválido en {name}")
            parent = Path(parent_directory)
            parent.mkdir(parents=True, exist_ok=True)
            root = parent / ("sesion-" + uuid4().hex)
            root.mkdir()
            (root / "assets").mkdir()
            if metadata_only:
                ref = "assets/" + uuid4().hex + original.suffix.lower()
                shutil.copyfile(original, root / ref)
            else:
                ref = "assets/" + uuid4().hex + Path(video_name).suffix.lower()
                video_path = root / ref
                with archive.open(video_name) as source, video_path.open("wb") as target:
                    shutil.copyfileobj(source, target, 1024 * 1024)
                available, has_audio = inspect_video(video_path, ffprobe)
                if original_video is not None:
                    original = Path(original_video)
                    if original.suffix.lower() not in VIDEO_EXTENSIONS or not original.is_file():
                        raise ValueError("El original seleccionado no es válido")
                    available, has_audio = compatible_original(video_path, original, ffprobe)
                    replacement_ref = "assets/" + uuid4().hex + original.suffix.lower()
                    shutil.copyfile(original, root / replacement_ref)
                    video_path.unlink()
                    ref = replacement_ref
            project = Project(contract["title"].strip(), clips=[])
            language = contract["output_language"]
            project.narration_defaults = {"language": language, "voice": VOICES[language][0],
                                          "speed": DEFAULT_SPEED[language]}
            cursor = 0
            def curtain(key):
                nonlocal cursor
                item = contract[key]
                scene = Scene(role=key, visual_only=True, linked=False)
                store_asset(root, scene, "image", item["image"], images[item["image"]])
                length = frames(item["duration_seconds"])
                project.scenes.append(scene)
                project.clips.append(Clip(uuid4().hex, scene.id, "image", cursor, cursor + length, automatic=False))
                cursor += length
            curtain("opening")
            for segment in contract["segments"]:
                start = round(segment["start_seconds"] * FPS)
                end = round(segment["end_seconds"] * FPS)
                if end <= start or end > available:
                    raise ValueError("Un intervalo supera la duración del vídeo o es demasiado corto")
                original = segment["audio"] == "original"
                if original and not has_audio:
                    raise ValueError("El vídeo no contiene audio original")
                length = end - start
                visual = segment.get("visual", {"kind": "video"}) if contract["version"] == 3 else {"kind": "video"}
                scene = Scene(script=segment["script"], video=ref, video_has_audio=has_audio,
                              visual_only=original, linked=True,
                              narration_target_frames=0 if original else length)
                kind = visual["kind"]
                if kind == "capture":
                    scene.image = capture_frame(root / ref, root, visual["at_seconds"], ffmpeg)
                elif kind == "image":
                    name = visual["image"]
                    store_asset(root, scene, "image", name, images[name])
                project.scenes.append(scene)
                project.clips.append(Clip(uuid4().hex, scene.id, "video" if kind == "video" else "image",
                                          cursor, cursor + length, offset=start if kind == "video" else 0,
                                          automatic=False))
                project.clips.append(Clip(uuid4().hex, scene.id, "video_audio" if original else "audio",
                                          cursor, cursor + length, offset=start if original else 0,
                                          automatic=False, subtitle_removed=original))
                cursor += length
            curtain("closing")
            validate_clips(project)
            project.save(root)
            return project, root
    except Exception as exc:
        if root is not None:
            shutil.rmtree(root, ignore_errors=True)
        if isinstance(exc, (BadZipFile, UnicodeError, json.JSONDecodeError, NotImplementedError, RuntimeError)):
            raise ValueError(f"No se pudo leer la sesión: {exc}") from exc
        raise
