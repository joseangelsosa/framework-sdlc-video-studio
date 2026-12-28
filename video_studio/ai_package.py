"""Paquete de entrada para una IA externa. El original de vídeo queda en Studio."""
from pathlib import Path
import re
from zipfile import ZIP_STORED, ZipFile, ZIP_DEFLATED


def safe_name(name):
    base = Path(name.replace("\\", "/")).name
    return re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", base).strip(" .") or "archivo"


def write_ai_package(destination, proxy, prompt, transcript=None, transcript_name=None,
                     logo=None, logo_name=None, references=None):
    """Escribe la copia ligera y los adjuntos sin incluir el vídeo original."""
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_suffix(".part")
    try:
        with ZipFile(temporary, "w", compression=ZIP_DEFLATED, compresslevel=1) as archive:
            archive.write(proxy, arcname=safe_name(Path(proxy).name), compress_type=ZIP_STORED)
            archive.writestr("PROMPT.txt", prompt)
            guide = ("Adjunta este paquete a tu IA si admite ZIP. Si no lo admite, descomprímelo y adjunta "
                     "el vídeo ligero y los archivos disponibles. Pega el contenido de PROMPT.txt si la IA "
                     "no lee el archivo de instrucciones. Responde sus preguntas antes de pedir el ZIP de "
                     "respuesta. Carga ese ZIP en el paso 4 de Video Studio.\n")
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
