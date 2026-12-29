"""Rutas compartidas por la preparación y la síntesis de voz."""
import os
from pathlib import Path
import sys

MODEL = "hexgrad/Kokoro-82M"


def cache_home():
    if sys.platform == "win32":
        base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData/Local"))
    elif sys.platform == "darwin":
        base = Path.home() / "Library/Caches"
    else:
        base = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache"))
    return base / "Video Studio"


def voice_runtime(interpreter):
    """Las rutas explícitas conservan la caché del entorno anterior."""
    automatic = interpreter == "auto"
    python = Path(sys.executable if automatic else interpreter).expanduser().absolute()
    root = cache_home() if automatic else python.parent.parent.parent / "cache"
    env = os.environ.copy()
    env.update(HF_HOME=str(root / "huggingface"), XDG_CACHE_HOME=str(root / "xdg"),
               HF_HUB_CACHE=str(root / "huggingface/hub"),
               TORCH_HOME=str(root / "torch"), HF_HUB_OFFLINE="1",
               TRANSFORMERS_OFFLINE="1", PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1")
    return python, env
