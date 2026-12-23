"""Picos de audio reales para la línea de tiempo."""
from array import array
from functools import lru_cache
import subprocess
import sys

FPS = 30
SAMPLE_RATE = 2000
BINS_PER_SECOND = 10


@lru_cache(maxsize=64)
def _extract(path, size, modified, ffmpeg):
    try:
        result = subprocess.run(
            [ffmpeg, "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(SAMPLE_RATE),
             "-f", "s16le", "pipe:1"], capture_output=True, timeout=120, check=True)
    except (OSError, subprocess.SubprocessError):
        return None
    samples = array("h")
    samples.frombytes(result.stdout[:len(result.stdout) // 2 * 2])
    if sys.byteorder != "little":
        samples.byteswap()
    if not samples:
        return None
    step = SAMPLE_RATE // BINS_PER_SECOND
    peaks = tuple(max(abs(v) for v in samples[i:i + step]) / 32768
                  for i in range(0, len(samples), step))
    duration = max(1, round(len(samples) * FPS / SAMPLE_RATE))
    return duration, peaks


def waveform(path, ffmpeg="ffmpeg"):
    try:
        stat = path.stat()
        return _extract(str(path), stat.st_size, stat.st_mtime_ns, ffmpeg)
    except OSError:
        return None


def svg_wave(data, identifier, offset, length, repeat=False):
    """Patrón en fotogramas que admite recortes y repetición musical."""
    if not data:
        return ""
    duration, peaks = data
    lines = []
    step = FPS / BINS_PER_SECOND
    for i, peak in enumerate(peaks):
        x = min(duration, (i + 0.5) * step)
        height = max(0.3, min(1, peak) * 13)
        lines.append(f"M{x:.2f} {16-height:.2f}v{2*height:.2f}")
    path = (f'<path d="{" ".join(lines)}" stroke="currentColor" '
            f'stroke-width="1.5" vector-effect="non-scaling-stroke"/>')
    if repeat:
        path = (f'<defs><pattern id="wave-{identifier}" width="{duration}" height="32" '
                f'patternUnits="userSpaceOnUse">{path}</pattern></defs>'
                f'<rect x="0" y="0" width="10000000" height="32" fill="url(#wave-{identifier})"/>')
    return (f'<svg class="vs-wave" viewBox="{offset} 0 {max(1, length)} 32" '
            f'preserveAspectRatio="none" data-duration="{duration}" aria-hidden="true">'
            f'{path}</svg>')
