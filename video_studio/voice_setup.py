"""Descarga y verifica los recursos de voz en el entorno instalado."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from .narration import VOICES
from .voice_environment import MODEL, voice_runtime


def check_video_tools():
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            raise RuntimeError(f"No se encuentra {tool} en PATH")
        subprocess.run([tool, "-version"], check=True, capture_output=True)
    encoders = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], check=True,
                              capture_output=True, text=True).stdout
    for codec in ("libx264", "aac"):
        if not any(len(parts := line.split()) > 1 and parts[1] == codec
                   for line in encoders.splitlines()):
            raise RuntimeError(f"FFmpeg no incluye el codificador {codec}")


def prepare(download=True):
    python, offline = voice_runtime("auto")
    if download:
        os.environ["HF_HUB_OFFLINE"] = "0"
        os.environ["HF_HOME"] = offline["HF_HOME"]
        os.environ["HF_HUB_CACHE"] = offline["HF_HUB_CACHE"]
        from huggingface_hub import snapshot_download
        snapshot_download(MODEL, cache_dir=str(Path(offline["HF_HOME"]) / "hub"),
                          allow_patterns=["config.json", "kokoro-v1_0.pth", "voices/*.pt"])
    worker = Path(__file__).with_name("kokoro_worker.py")
    with tempfile.TemporaryDirectory(prefix="video-voice-check-") as directory:
        for language, voices in VOICES.items():
            for voice in voices:
                output = Path(directory) / "check.wav"
                output.unlink(missing_ok=True)
                request = {"segments": ["Prueba de voz." if language == "es" else "Voice check."],
                           "language": language, "voice": voice, "speed": 1.0, "output": str(output)}
                result = subprocess.run([str(python), str(worker)], input=json.dumps(request),
                                        encoding="utf-8", capture_output=True, env=offline, timeout=1800)
                if result.returncode or not output.is_file() or not output.stat().st_size:
                    raise RuntimeError(f"Falló {language}/{voice}: {result.stderr[-3000:]}")
                print(f"Voz local verificada: {language}/{voice}", flush=True)


def main():
    try:
        check_video_tools()
        if "--tools-only" not in sys.argv[1:]:
            prepare(download="--verify" not in sys.argv[1:])
    except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
        print(f"Preparación incompleta: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
