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
from video_studio.prompt_profiles import VISUAL_GUIDANCE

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
    return """Prepara un vídeo editado a partir de la grabación que adjuntaré. Puedo adjuntar también una transcripción. Recorre toda la grabación y usa la transcripción como apoyo. Si falta, transcribe el audio. Detecta el idioma original y pregúntame el idioma en el que quiero generar el vídeo. Espera mi respuesta antes de preparar el paquete. Pregunta también por público, objetivo y duración si faltan.

Selecciona intervalos de la grabación original que cuenten una historia clara. Ordénalos según el montaje deseado. Usa segundos desde el inicio del archivo, con precisión de fotograma. No inventes escenas ni tiempos. Evita cortes a mitad de frase. Incluye la grabación recibida completa como un único archivo compartido, sin recodificarla ni recortarla. Si recibes una copia ligera, conserva exactamente su inicio y línea temporal.

Si el idioma de salida coincide con el original, decide para cada intervalo si conviene conservar su audio por claridad y relevancia o sustituirlo por una narración. Si difieren, traduce fielmente lo que se dice al idioma de salida y usa audio script en todos los intervalos. Nunca superpongas la voz original con la narración. En cada intervalo script contiene el texto exacto que se narrará. Redáctalo para que quepa en su duración. En intervalos original escribe en script la transcripción literal como referencia. No se sintetizará. Los idiomas de voz local disponibles son es, en-US y en-GB. Si el idioma solicitado no está disponible, avísame para elegir uno compatible.

Genera dos imágenes horizontales 16:9 sin texto para apertura y cierre. Entrega un ZIP descargable con session.json, el vídeo original y las dos imágenes en la misma carpeta. El JSON debe indicar el idioma original y el idioma de salida elegido. Usa audio original solo cuando los idiomas coincidan. Los intervalos pueden estar en otro orden o repetirse. Los segundos de inicio y fin pertenecen al archivo original, con fin exclusivo. Las cortinillas no llevan voz. Si no puedes analizar el vídeo o entregar alguno de los archivos, indícalo y no inventes resultados.

Este es un ejemplo de formato. Adapta todos los valores al vídeo real.
""" + VISUAL_GUIDANCE + "\n\n" + json.dumps(example(), ensure_ascii=False, indent=2)


def metadata_example(source_id, source_frames):
    data = example()
    data["version"] = 2
    del data["source_video"]
    data.update(source_id=source_id, source_frames=source_frames)
    return data


def metadata_prompt(source_id, source_frames):
    return """Analiza la copia ligera que adjuntaré. Puedo aportar una transcripción.
Recorre toda la grabación. Si falta la transcripción, transcribe el audio.
Detecta el idioma original y pregúntame el idioma de salida, el público,
el objetivo y la duración deseada. Espera mis respuestas.

Selecciona intervalos desde el inicio de la copia, en segundos, y ordénalos
para contar una historia clara. Evita cortar frases. Si los idiomas coinciden,
elige audio original cuando sea claro y relevante, o script para narrar.
Nunca superpongas la voz original con la narración. Si los idiomas difieren,
traduce fielmente cada fragmento al idioma de salida y usa audio script.
Escribe en script el texto exacto de la narración o la transcripción literal
si audio es original. Ajusta la longitud del guion al intervalo.
La voz local admite es, en-US y en-GB.

Genera dos imágenes de cortinilla horizontales 16:9 sin texto ni voz.
Entrega un ZIP con únicamente session.json, INICIO.png y FIN.png.
No incluyas ningún vídeo ni audio en el ZIP. Video Studio conserva el original.
Conserva exactamente source_id y source_frames del ejemplo. Los tiempos se
refieren a la grabación completa desde su inicio. El fin es exclusivo.
Si no puedes analizar la copia o generar los archivos, indícalo.

""" + VISUAL_GUIDANCE + "\n\nEjemplo de contrato\n" + json.dumps(metadata_example(source_id, source_frames), ensure_ascii=False, indent=2)


def mixed_example(source_id, source_frames, visual_policy="original"):
    data = metadata_example(source_id, source_frames)
    data["version"] = 3
    for segment in data["segments"]:
        segment["visual"] = {"kind": "video"}
    if visual_policy == "generated" and data["segments"]:
        data["segments"][0]["visual"] = {"kind": "image", "image": "ILUSTRACION_01.png"}
    return data


def mixed_prompt(source_id, source_frames, visual_policy="original"):
    return """Analiza la copia ligera completa que adjuntaré. Puedo aportar una transcripción.
Detecta el idioma original y pregúntame el idioma de salida, el público, el objetivo y la duración.
Espera mis respuestas. Selecciona momentos importantes según el perfil de comportamiento.

Ordena los segmentos para contar una historia clara. start_seconds y end_seconds
son tiempos en segundos de la grabación completa, con fin exclusivo. Conserva frases completas.
Para cada segmento elige visual.kind entre video, capture e image.
Usa capture con at_seconds para fotogramas del original y video para intervalos de la grabación.
Usa image con image para archivos de imagen incluidos en la respuesta.
Aplica la prioridad visual indicada en el prompt.
Incluye las imágenes elegidas en el ZIP con el nombre exacto de visual.image.
Las capturas las extrae Video Studio del original. No incluyas vídeos en el ZIP.

Si los idiomas coinciden puedes usar audio original o script según claridad y relevancia.
Si difieren traduce al idioma de salida y usa script. Nunca superpongas voces.
En script escribe la narración exacta o la transcripción literal si audio es original.
La voz local admite es, en-US y en-GB. Ajusta la narración al intervalo.
Entrega INICIO.png y FIN.png como cortinillas horizontales sin texto añadido.
Para las cortinillas aplica la prioridad visual elegida. Puedes reutilizar un fotograma pertinente o una referencia.
Si necesitas generar una imagen y la prioridad es el vídeo original, solicita mi autorización antes de hacerlo,
salvo los esquemas informativos solicitados para resúmenes de reuniones o información a compartir.
Si corresponde, incorpora el logo validado según las instrucciones generales.
Entrega session.json, las cortinillas y las imágenes elegidas. No incluyas audio ni vídeo.
Conserva source_id y source_frames exactamente. Si no puedes generar un recurso, avísame.

Ejemplo de contrato. Adapta los segmentos y recursos al vídeo real.
""" + VISUAL_GUIDANCE + "\n\n" + json.dumps(mixed_example(source_id, source_frames, visual_policy), ensure_ascii=False, indent=2)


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
