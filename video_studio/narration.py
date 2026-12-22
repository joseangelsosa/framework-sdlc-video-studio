"""Cliente del proceso local de síntesis."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import wave

from .project import store_asset

VOICES = {
    "es": ("ef_dora", "em_alex"),
    "en-US": ("af_heart", "am_michael"),
    "en-GB": ("bf_emma", "bm_george"),
}
DEFAULT_SPEED = {"es": 0.9, "en-US": 1.0, "en-GB": 1.0}
DEFAULT_PYTHON = str(Path.home() / "Projects/tts-evaluation/.venv/bin/python")


def segments(text, limit=350):
    """Conserva el texto y sus espacios al dividir por frases o palabras."""
    parts = []
    remaining = text
    while len(remaining) > limit:
        prefix = remaining[:limit]
        sentences = list(re.finditer(r"(?<=[.!?。])\s+", prefix))
        spaces = list(re.finditer(r"\s+", prefix))
        choices = sentences or spaces
        cut = choices[-1].end() if choices else limit
        parts.append(remaining[:cut])
        remaining = remaining[cut:]
    if remaining:
        parts.append(remaining)
    return parts


def generate(scene, directory, interpreter, language, voice, speed):
    if not scene.script.strip():
        raise ValueError("El guion está vacío")
    if language not in VOICES or voice not in VOICES[language] or not 0.5 <= speed <= 2:
        raise ValueError("Idioma, voz o velocidad incompatibles")
    python = Path(interpreter).expanduser().absolute()
    if not python.is_file():
        raise ValueError("No se encuentra el intérprete de Kokoro")
    root = python.parent.parent.parent
    env = os.environ.copy()
    env.update({
        "HF_HOME": str(root / "cache/huggingface"),
        "XDG_CACHE_HOME": str(root / "cache/xdg"),
        "TORCH_HOME": str(root / "cache/torch"),
        "HF_HUB_OFFLINE": "1",
        "TRANSFORMERS_OFFLINE": "1",
        "PYTHONDONTWRITEBYTECODE": "1",
    })
    chunks = segments(scene.script)
    with tempfile.TemporaryDirectory(prefix="video-narration-") as temp:
        output = Path(temp) / "narration.wav"
        request = {"segments": chunks, "language": language, "voice": voice,
                   "speed": speed, "output": str(output)}
        try:
            result = subprocess.run(
                [str(python), str(Path(__file__).with_name("kokoro_worker.py"))],
                input=json.dumps(request), text=True, capture_output=True, env=env,
                timeout=1800, check=False,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise RuntimeError(f"No se pudo completar la síntesis: {exc}") from exc
        if result.returncode:
            raise RuntimeError(result.stderr[-3000:] or "Kokoro terminó con un error")
        metadata = json.loads(result.stdout)
        with wave.open(str(output), "rb") as audio:
            if audio.getnframes() <= 0 or audio.getframerate() != 24000 or audio.getnchannels() != 1:
                raise ValueError("Kokoro produjo un WAV inválido")
            duration = audio.getnframes() / audio.getframerate()
        metadata.update({"text_sha256": hashlib.sha256(scene.script.encode()).hexdigest(),
                         "segments": chunks, "language": language, "voice": voice,
                         "speed": speed, "duration_seconds": duration,
                         "warnings": result.stderr[-10000:]})
        store_asset(directory, scene, "audio", "narration.wav", output.read_bytes())
        scene.narration = metadata
    return metadata
