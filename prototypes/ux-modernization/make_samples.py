"""Regenera las muestras locales en macOS con say y ffmpeg.

La demo utiliza los WAV ya incluidos y no necesita estas herramientas para abrirse.
"""
from array import array
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import wave

ROOT = Path(__file__).resolve().parent
RATE = 24000
DURATION = 18
CAPTIONS = {
    "Texto de apertura": [[0, 2, "La luz del amanecer"], [2, 5.8, "ilumina las montañas."]],
    "Montañas al amanecer": [[0, 2.1, "El sol aparece"], [2.1, 4.4, "entre las cumbres."]],
    "El valle azul": [[0, 3, "En el valle azul,"], [3, 7.2, "el lago refleja el cielo y las montañas."]],
}
PHRASES = [
    (0.1, "La luz del amanecer"),
    (2.1, "ilumina las montañas."),
    (6.5, "El sol aparece"),
    (8.5, "entre las cumbres."),
    (10.9, "En el valle azul,"),
    (13.8, "el lago refleja el cielo y las montañas."),
]


def run(*args):
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL)


def read_pcm(path):
    with wave.open(str(path), "rb") as src:
        assert (src.getnchannels(), src.getsampwidth(), src.getframerate()) == (1, 2, RATE)
        data = array("h", src.readframes(src.getnframes()))
    if sys.byteorder != "little":
        data.byteswap()
    return data


def write_pcm(path, data):
    if sys.byteorder != "little":
        data = array("h", data)
        data.byteswap()
    with wave.open(str(path), "wb") as out:
        out.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        out.writeframes(data.tobytes())


def peaks(data):
    step = RATE // 25
    return [round(max(abs(v) for v in data[i:i + step]) / 32768, 3)
            for i in range(0, len(data), step)]


def main():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        voice = array("h", [0]) * (RATE * DURATION)
        for i, (start, phrase) in enumerate(PHRASES):
            aiff, wav = tmp / f"{i}.aiff", tmp / f"{i}.wav"
            run("say", "-v", "Mónica", "-r", "165", "-o", str(aiff), phrase)
            run("ffmpeg", "-loglevel", "error", "-y", "-i", str(aiff),
                "-ac", "1", "-ar", str(RATE), "-c:a", "pcm_s16le", str(wav))
            samples = read_pcm(wav)
            offset = round(start * RATE)
            if offset + len(samples) > len(voice):
                raise ValueError("La frase excede la duración del ejemplo")
            voice[offset:offset + len(samples)] = samples
        write_pcm(ROOT / "voice-test.wav", voice)
        music_path = ROOT / "music-test.wav"
        source = ROOT.parent.parent / "media/viacheslavstarostin-background-music-642002.mp3"
        run("ffmpeg", "-loglevel", "error", "-y", "-i", str(source), "-t", str(DURATION),
            "-ac", "1", "-ar", str(RATE), "-af", "afade=t=out:st=17:d=1",
            "-c:a", "pcm_s16le", str(music_path))
        data = {"voice": peaks(voice), "music": peaks(read_pcm(music_path))}
        (ROOT / "waveforms.js").write_text("window.samplePeaks = " + json.dumps(data) + ";\nwindow.sampleCaptions = " + json.dumps(CAPTIONS, ensure_ascii=False) + ";\n")


if __name__ == "__main__":
    main()
