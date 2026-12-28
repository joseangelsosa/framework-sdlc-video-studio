"""Compara la preparación de imágenes estáticas anterior y la actual.

Mide trabajo local de preparación con imágenes sintéticas, no latencia del navegador.
Requiere FFmpeg disponible. No modifica proyectos.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile
import time


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--images", type=int, default=3)
    parser.add_argument("--ffmpeg", default="ffmpeg")
    args = parser.parse_args()
    if args.images < 1:
        parser.error("--images debe ser positivo")
    with tempfile.TemporaryDirectory(prefix="video-studio-benchmark-") as directory:
        root = Path(directory)
        sources = []
        for i in range(args.images):
            source = root / f"image-{i}.ppm"
            source.write_bytes(b"P6\n1920 1080\n255\n" + bytes((40 + i % 200, 80, 120)) * (1920 * 1080))
            sources.append(source)
        start = time.perf_counter()
        for i, source in enumerate(sources):
            subprocess.run([args.ffmpeg, "-v", "error", "-y", "-loop", "1", "-i", str(source), "-t", "1",
                            "-filter_threads", "1", "-vf",
                            "scale=1280:720:force_original_aspect_ratio=decrease:force_divisible_by=2,"
                            "pad=1280:720:(ow-iw)/2:(oh-ih)/2,setsar=1",
                            "-r", "24", "-an", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "28",
                            "-pix_fmt", "yuv420p", "-threads", "2", "-movflags", "+faststart",
                            str(root / f"old-{i}.mp4")], check=True)
        encoded = time.perf_counter() - start
        start = time.perf_counter()
        for source in sources:
            source.stat()
        direct = time.perf_counter() - start
        print(f"Imágenes: {len(sources)}")
        print(f"Codificación anterior: {encoded:.3f} s")
        print(f"Consulta de recursos directos: {direct:.6f} s")
        print("No mide carga, decodificación ni reproducción en el navegador.")


if __name__ == "__main__":
    main()
