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


def detect_language(text):
    """Detecta español e inglés con palabras frecuentes; usa español si hay empate."""
    words = re.findall(r"[^\W\d_]+", text.lower(), re.UNICODE)
    spanish = set("el la los las un una unos unas de del que y en es por para con se al su sus como más pero este esta estos estas sobre una son está están".split())
    english = set("the a an of and in is for with to on this that these those are as but from by it its be was were".split())
    es = sum(word in spanish for word in words) + sum(bool(re.search(r"[ñáéíóúü¿¡]", word)) for word in words)
    en = sum(word in english for word in words)
    return "en-US" if en > es else "es"


def voice_config(scene, defaults=None):
    """Resuelve las preferencias guardadas o la voz automática del guion."""
    settings = scene.voice_settings
    if not settings or settings.get("inherit"):
        settings = defaults or {}
    language = settings.get("language") or detect_language(scene.script)
    if language not in VOICES:
        language = detect_language(scene.script)
    voice = settings.get("voice")
    if voice not in VOICES[language]:
        voice = VOICES[language][0]
    speed = settings.get("speed", DEFAULT_SPEED[language])
    return language, voice, speed


def narration_status(scene, defaults=None):
    if not scene.audio:
        return "Pendiente"
    expected = scene.narration.get("text_sha256")
    if expected and expected != hashlib.sha256(scene.script.encode()).hexdigest():
        return "Desactualizada"
    if (scene.voice_settings or defaults) and scene.narration.get("voice"):
        language, voice, speed = voice_config(scene, defaults)
        if (scene.narration.get("language"), scene.narration.get("voice"), scene.narration.get("speed")) != (language, voice, speed):
            return "Desactualizada"
    return "Lista"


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
        try:
            with wave.open(str(output), "rb") as audio:
                if audio.getnframes() <= 0 or audio.getframerate() != 24000 or audio.getnchannels() != 1:
                    raise ValueError("Kokoro produjo un WAV inválido")
                duration = audio.getnframes() / audio.getframerate()
        except (wave.Error, EOFError) as exc:
            raise ValueError("Kokoro produjo un WAV inválido") from exc
        metadata.update({"text_sha256": hashlib.sha256(scene.script.encode()).hexdigest(),
                         "segments": chunks, "language": language, "voice": voice,
                         "speed": speed, "duration_seconds": duration,
                         "warnings": result.stderr[-10000:]})
        store_asset(directory, scene, "audio", "narration.wav", output.read_bytes())
        scene.narration = metadata
    return metadata
