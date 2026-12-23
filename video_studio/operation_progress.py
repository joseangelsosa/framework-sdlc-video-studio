"""Nombres de salida y comunicación de avances de operaciones."""
from datetime import datetime
from pathlib import Path
import re
import unicodedata


def reserve_export(directory, title, now=None):
    """Reserva un nombre sin sobrescribir exportaciones existentes."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    safe_title = unicodedata.normalize("NFC", title)
    safe_title = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", safe_title).strip(" .")
    safe_title = safe_title.encode("utf-8")[:180].decode("utf-8", errors="ignore").rstrip(" .") or "Vídeo"
    stamp = (now or datetime.now()).strftime("%d-%m-%Y_%H-%M")
    stem = f"{safe_title}_{stamp}"
    counter = 1
    while True:
        suffix = "" if counter == 1 else f"_{counter}"
        target = directory / f"{stem}{suffix}.mp4"
        try:
            with target.open("xb"):
                pass
            return target
        except FileExistsError:
            counter += 1
