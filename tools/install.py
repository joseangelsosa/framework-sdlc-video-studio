"""Instala Video Studio desde este árbol de fuentes. Requiere Python de 64 bits."""
import argparse
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import venv

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from video_studio.platform_tools import refresh_tool_path


def run(*args):
    print(">", *args, flush=True)
    subprocess.run(args, cwd=ROOT, check=True)


def system_tools():
    if sys.platform == "darwin":
        if not shutil.which("brew"):
            raise RuntimeError("Instala Homebrew según README y vuelve a ejecutar el instalador.")
        if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
            run("brew", "install", "ffmpeg")
    elif sys.platform == "win32":
        refresh_tool_path()
        if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
            if not shutil.which("winget"):
                raise RuntimeError("Instala App Installer (winget) o FFmpeg según README.")
            run("winget", "install", "--id", "Gyan.FFmpeg", "--exact",
                "--accept-package-agreements", "--accept-source-agreements")
            refresh_tool_path()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--system", action="store_true", help="Instalar FFmpeg mediante brew o winget si falta")
    parser.add_argument("--without-voice", action="store_true", help="Instalar la aplicación sin Kokoro")
    args = parser.parse_args()
    if sys.platform not in ("darwin", "win32"):
        parser.error("Este instalador está preparado para macOS y Windows.")
    if sys.version_info[:2] not in ((3, 11), (3, 12)) or sys.maxsize <= 2**32:
        parser.error("Usa Python 3.11 o 3.12 de 64 bits.")
    machine = platform.machine().lower()
    supported_voice = ((sys.platform == "darwin" and machine in ("arm64", "aarch64"))
                       or (sys.platform == "win32" and machine in ("amd64", "x86_64")))
    if not args.without_voice and not supported_voice:
        parser.error("Kokoro requiere Apple Silicon o Windows x64 en esta instalación. "
                     "Usa --without-voice para importar audio.")
    try:
        refresh_tool_path()
        if args.system:
            system_tools()
        for tool in ("ffmpeg", "ffprobe"):
            if not shutil.which(tool):
                raise RuntimeError(f"Falta {tool}. Usa --system o consulta README.")
        directory = ROOT / ".venv"
        python = directory / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
        if not python.is_file():
            venv.EnvBuilder(with_pip=True).create(directory)
        run(str(python), "-m", "pip", "install", "--upgrade", "pip")
        run(str(python), "-m", "pip", "install", "-e", "." if args.without_voice else ".[voice]")
        if not args.without_voice:
            run(str(python), "-m", "spacy", "download", "en_core_web_sm")
            run(str(python), "-m", "video_studio.voice_setup")
        else:
            run(str(python), "-m", "video_studio.voice_setup", "--tools-only")
        print(f"Listo. Inicia con: {python} -m video_studio.ui")
    except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
        print(f"Instalación incompleta: {exc}\nCorrige el problema y vuelve a ejecutar el instalador.",
              file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
