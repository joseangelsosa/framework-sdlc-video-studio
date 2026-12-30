"""Genera señales de prueba y sus picos reales para el prototipo local."""
from array import array
import json
import math
from pathlib import Path
import random
import sys
import wave

ROOT = Path(__file__).parent
RATE = 8000


def sample(name, seconds, seed):
    rng = random.Random(seed)
    samples = array("h")
    for i in range(RATE * seconds):
        t = i / RATE
        envelope = (0.12 + 0.88 * abs(math.sin(t * (2.7 if seed == 1 else 0.8))) ** 2)
        if seed == 1:
            envelope *= min(1, (t % 1.8) * 7, (1.8 - t % 1.8) * 5)
        signal = (rng.random() * 2 - 1) * envelope * 0.6
        samples.append(round(32767 * signal))
    little = array("h", samples)
    if sys.byteorder != "little":
        little.byteswap()
    with wave.open(str(ROOT / (name + ".wav")), "wb") as out:
        out.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        out.writeframes(little.tobytes())
    step = RATE // 25
    return [round(max(abs(v) for v in samples[i:i + step]) / 32768, 3)
            for i in range(0, len(samples), step)]


peaks = {"voice": sample("voice-test", 18, 1), "music": sample("music-test", 18, 2)}
(ROOT / "waveforms.js").write_text("window.samplePeaks = " + json.dumps(peaks) + ";\n")
