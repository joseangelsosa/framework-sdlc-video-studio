"""Cliente del proceso local de síntesis."""
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import wave

from .project import store_asset
from .pronunciation import spoken_text, text_hash

VOICES = {
    "es": ("ef_dora", "em_alex"),
    "en-US": ("af_heart", "am_michael"),
    "en-GB": ("bf_emma", "bm_george"),
}
DEFAULT_SPEED = {"es": 0.9, "en-US": 1.0, "en-GB": 1.0}
DEFAULT_PYTHON = str(Path.home() / "Projects/tts-evaluation/.venv/bin/python")


def voice_preferences(defaults=None):
    """Normaliza preferencias antiguas y voces por idioma para el editor."""
    defaults = defaults or {}
    voices = {lang: {"voice": values[0], "speed": DEFAULT_SPEED[lang]} for lang, values in VOICES.items()}
    for lang, item in defaults.get("voices", {}).items():
        if lang in voices:
            voices[lang] = dict(item)
    lang = defaults.get("language")
    if lang in VOICES and "voice" in defaults:
        voices[lang] = {"voice": defaults["voice"], "speed": defaults.get("speed", DEFAULT_SPEED[lang])}
    return {"language": lang if lang in VOICES else "auto",
            "english_variant": defaults.get("english_variant", "en-US"), "voices": voices}


def valid_voice_defaults(defaults):
    if not isinstance(defaults, dict):
        return False
    if not defaults:
        return True
    lang = defaults.get("language")
    if lang not in (*VOICES, "auto") or defaults.get("english_variant", "en-US") not in ("en-US", "en-GB"):
        return False

    def valid_entry(language, entry):
        return (isinstance(entry, dict) and entry.get("voice") in VOICES[language]
                and type(entry.get("speed")) in (int, float) and 0.5 <= entry["speed"] <= 2)

    if lang != "auto" and not valid_entry(lang, defaults):
        return False
    voices = defaults.get("voices", {})
    return isinstance(voices, dict) and all(k in VOICES and valid_entry(k, v) for k, v in voices.items())


def make_voice_defaults(language, voice, speed, automatic):
    """Conserva las elecciones por idioma al cambiar entre modo fijo y automático."""
    base = voice_preferences()
    result = {"language": language, "english_variant": automatic["english_variant"],
              "voices": automatic["voices"]}
    if language != "auto":
        result.update(voice=voice, speed=speed)
        result["voices"] = {**result["voices"], language: {"voice": voice, "speed": speed}}
    if language == "auto" and result == base:
        return {}
    if language != "auto" and result["english_variant"] == "en-US" and all(
            result["voices"][key] == base["voices"][key] for key in VOICES if key != language):
        return {"language": language, "voice": voice, "speed": speed}
    return result


def detect_language(text):
    """Detecta español e inglés con palabras frecuentes; usa español si hay empate."""
    words = re.findall(r"[^\W\d_]+", text.lower(), re.UNICODE)
    spanish = set("el la los las un una unos unas de del que y en es por para con se al su sus como más pero este esta estos estas sobre una son está están".split())
    english = set("the a an of and in is for with to on this that these those are as but from by it its be was were hello world".split())
    es = sum(word in spanish for word in words) + sum(bool(re.search(r"[ñáéíóúü¿¡]", word)) for word in words)
    en = sum(word in english for word in words)
    return "en-US" if en > es else "es"


def voice_config(scene, defaults=None):
    """Resuelve las preferencias guardadas o la voz automática del guion."""
    settings = scene.voice_settings
    if settings.get("automatic") and not settings.get("inherit"):
        settings = {}
    elif not settings or settings.get("inherit") or not settings.get("language"):
        settings = defaults or {}
    language = settings.get("language")
    if not language or language == "auto":
        language = detect_language(scene.script)
        if language == "en-US":
            language = settings.get("english_variant", "en-US")
    if language not in VOICES:
        language = detect_language(scene.script)
    entry = settings.get("voices", {}).get(language, settings)
    voice = entry.get("voice")
    if voice not in VOICES[language]:
        voice = VOICES[language][0]
    speed = entry.get("speed", DEFAULT_SPEED[language])
    return language, voice, speed


def text_is_current(scene, pronunciations=None):
    expected = scene.narration.get("text_sha256")
    if not expected:
        return True
    if expected != text_hash(scene.script):
        return False
    spoken_expected = scene.narration.get("spoken_text_sha256", expected)
    return spoken_expected == text_hash(spoken_text(scene.script, pronunciations))


def narration_status(scene, defaults=None, pronunciations=None):
    if not scene.audio:
        return "Pendiente"
    if not text_is_current(scene, pronunciations):
        return "Desactualizada"
    if scene.narration.get("voice"):
        language, voice, speed = voice_config(scene, defaults)
        if (scene.narration.get("language"), scene.narration.get("voice"), scene.narration.get("speed")) != (language, voice, speed):
            return "Desactualizada"
    return "Lista"


def live_narration_scenes(project):
    """Bloques narrables cuya pista de voz sigue presente en el montaje."""
    from .timeline import live_scene_ids
    live = live_scene_ids(project, "audio")
    return [scene for scene in project.scenes
            if scene.id in live and not scene.visual_only and scene.script.strip()]


def project_voice_scenes(project):
    """Bloques vivos de Kokoro y pendientes afectados por la selección general."""
    return [scene for scene in live_narration_scenes(project)
            if (not scene.audio or (not scene.narration.get("imported") and
                 (scene.narration.get("voice") or scene.narration.get("text_sha256"))))]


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


def fit_narration(path, target_frames, ffmpeg="ffmpeg"):
    """Ajusta un WAV de síntesis al intervalo reservado y conserva un margen al acelerar."""
    from .timeline import FPS
    if not target_frames:
        return
    path = Path(path)
    with wave.open(str(path), "rb") as stream:
        params = stream.getparams()
        duration = stream.getnframes() / stream.getframerate()
    target = target_frames / FPS
    if duration > target:
        tempo = duration / target * 1.02
        if tempo > 2:
            raise ValueError("El guion es demasiado largo para el intervalo. Acórtalo y regenera la voz.")
        adjusted = path.with_name("adjusted.wav")
        from .render import run
        run([ffmpeg, "-v", "error", "-y", "-i", str(path), "-af", f"atempo={tempo:.9f}",
             "-c:a", "pcm_s16le", str(adjusted)])
        adjusted.replace(path)
    with wave.open(str(path), "rb") as stream:
        params = stream.getparams()
        count = round(target * params.framerate)
        if stream.getnframes() > count:
            raise ValueError("La voz ajustada supera el intervalo. Acorta el guion.")
        data = stream.readframes(stream.getnframes())
    frame_bytes = params.nchannels * params.sampwidth
    with wave.open(str(path), "wb") as stream:
        stream.setparams(params)
        stream.writeframes(data + b"\x00" * ((count - len(data) // frame_bytes) * frame_bytes))


def generate(scene, directory, interpreter, language, voice, speed, progress_path=None, pronunciations=None, ffmpeg="ffmpeg"):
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
    effective_text = spoken_text(scene.script, pronunciations)
    chunks = segments(effective_text)
    with tempfile.TemporaryDirectory(prefix="video-narration-") as temp:
        output = Path(temp) / "narration.wav"
        request = {"segments": chunks, "language": language, "voice": voice,
                   "speed": speed, "output": str(output)}
        if progress_path is not None:
            request["progress_path"] = str(progress_path)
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
        if scene.narration_target_frames:
            fit_narration(output, scene.narration_target_frames, ffmpeg)
        metadata = json.loads(result.stdout)
        try:
            with wave.open(str(output), "rb") as audio:
                if audio.getnframes() <= 0 or audio.getframerate() != 24000 or audio.getnchannels() != 1:
                    raise ValueError("Kokoro produjo un WAV inválido")
                duration = audio.getnframes() / audio.getframerate()
        except (wave.Error, EOFError) as exc:
            raise ValueError("Kokoro produjo un WAV inválido") from exc
        metadata.update({"text_sha256": text_hash(scene.script), "spoken_text_sha256": text_hash(effective_text),
                         "segments": chunks, "language": language, "voice": voice,
                         "speed": speed, "duration_seconds": duration,
                         "warnings": result.stderr[-10000:]})
        store_asset(directory, scene, "audio", "narration.wav", output.read_bytes())
        scene.narration = metadata
    return metadata


def preview_pronunciation(text, interpreter, defaults=None):
    """Genera una muestra temporal con las preferencias de voz del proyecto."""
    from .project import Scene, asset_path

    scene = Scene(script=text)
    language, voice, speed = voice_config(scene, defaults)
    with tempfile.TemporaryDirectory(prefix="video-pronunciation-") as directory:
        generate(scene, directory, interpreter, language, voice, speed)
        return asset_path(directory, scene.audio).read_bytes()


def validate_fragment_narration(scene, clips, duration_seconds):
    """Conserva el intervalo fuente de cada fragmento al regenerar su voz."""
    if not scene.split_fragment:
        return
    from .timeline import FPS
    available = round(duration_seconds * FPS)
    if any(c.scene_id == scene.id and c.kind == "audio" and
           c.offset + c.end - c.start > available for c in clips):
        raise ValueError("La voz nueva no cubre el intervalo del fragmento. Se conserva la anterior.")
