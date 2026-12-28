"""Paquete de entrada para una IA externa. El original de vídeo queda en Studio."""
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZIP_STORED, ZipFile, ZIP_DEFLATED


def safe_name(name):
    base = Path(name.replace("\\", "/")).name
    return re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", base).strip(" .") or "archivo"


def write_ai_package(destination, proxy, prompt, transcript=None, transcript_name=None,
                     logo=None, logo_name=None, references=None, *, video_name=None):
    """Escribe un paquete para IA con vídeo opcional y sus adjuntos."""
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_suffix(".part")
    try:
        with ZipFile(temporary, "w", compression=ZIP_DEFLATED, compresslevel=1) as archive:
            if proxy is not None:
                archive.write(proxy, arcname=safe_name(video_name or Path(proxy).name), compress_type=ZIP_STORED)
                guide = ("Adjunta este paquete a tu IA si admite ZIP. Si no lo admite, descomprímelo y adjunta "
                         "el vídeo y los archivos disponibles. ")
            else:
                reuse = ("Usa el vídeo de análisis que ya compartí en esta conversación. "
                         "Si no tienes acceso a él, pídeme que lo adjunte antes de continuar.\n\n")
                prompt = reuse + prompt
                guide = ("Este paquete no contiene vídeo. Adjúntalo a la misma conversación donde compartiste "
                         "la versión completa. Si la IA no conserva el vídeo, vuelve a adjuntarlo. ")
            archive.writestr("PROMPT.txt", prompt)
            guide += ("Pega el contenido de PROMPT.txt si la IA no lee el archivo de instrucciones. "
                      "Responde sus preguntas antes de pedir el ZIP de respuesta. "
                      "Carga ese ZIP en el paso 4 de Video Studio.\n")
            archive.writestr("LEEME.txt", guide)
            if transcript is not None and transcript_name:
                archive.writestr("transcripcion/" + safe_name(transcript_name), transcript)
            if logo is not None and logo_name:
                archive.writestr("logo/" + safe_name(logo_name), logo)
            for name, data in (references or {}).items():
                archive.writestr("referencias/" + safe_name(name), data)
        temporary.replace(destination)
    finally:
        temporary.unlink(missing_ok=True)
    return destination


FULL_PACKAGE = "VideoStudio-IA-completo.zip"
TEXT_PACKAGE = "VideoStudio-IA-sin-video.zip"


def write_ai_bundle(destination, proxy, prompt, transcript=None, transcript_name=None,
                    logo=None, logo_name=None, references=None, *, video_name=None):
    """Crea un contenedor con dos ZIP independientes."""
    if proxy is None or not Path(proxy).is_file():
        raise ValueError("Falta el vídeo de análisis.")
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as folder:
        folder = Path(folder)
        args = (prompt, transcript, transcript_name, logo, logo_name, references)
        full = write_ai_package(folder / FULL_PACKAGE, proxy, *args, video_name=video_name)
        text = write_ai_package(folder / TEXT_PACKAGE, None, *args)
        bundle = folder / "bundle.zip"
        with ZipFile(bundle, "w", compression=ZIP_STORED) as archive:
            archive.write(full, full.name)
            archive.write(text, text.name)
        bundle.replace(destination)
    return destination
