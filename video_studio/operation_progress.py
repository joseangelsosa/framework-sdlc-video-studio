"""Nombres de salida y comunicación de avances de operaciones."""
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
import re
from threading import Lock
import unicodedata


class RenderCancelled(Exception):
    """El usuario ha detenido un render antes de publicar su resultado."""


class RenderCancellation:
    """Coordina la petición de la interfaz con el trabajador y su proceso hijo."""

    def __init__(self):
        self._lock = Lock()
        self._cancelled = False
        self._published = False
        self._process = None

    @property
    def cancelled(self):
        with self._lock:
            return self._cancelled

    @property
    def published(self):
        with self._lock:
            return self._published

    def check(self):
        if self.cancelled:
            raise RenderCancelled("Render cancelado")

    def request(self):
        """Detiene solo el proceso de este render, sin bloquear la interfaz."""
        with self._lock:
            if self._cancelled or self._published:
                return False
            self._cancelled = True
            if self._process is not None:
                self._process.kill()
            return True

    @contextmanager
    def track(self, process):
        with self._lock:
            self._process = process
            if self._cancelled:
                process.kill()
        try:
            yield
        finally:
            with self._lock:
                self._process = None
            self.check()

    def publish(self, result, destination):
        """La publicación y la petición de cancelar son mutuamente excluyentes."""
        with self._lock:
            if self._cancelled:
                raise RenderCancelled("Render cancelado")
            result.replace(destination)
            self._published = True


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
