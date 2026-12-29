"""Proceso ejecutado con el Python del entorno existente de Kokoro."""
from contextlib import redirect_stdout
from importlib.metadata import version
from importlib.util import find_spec
import json
import os
from pathlib import Path
import sys
import time


def main():
    request = json.load(sys.stdin)
    if request["language"] in ("en-US", "en-GB") and find_spec("en_core_web_sm") is None:
        raise RuntimeError("Falta en_core_web_sm. Ejecuta el instalador de Video Studio con conexión.")
    progress_path = Path(request["progress_path"]) if request.get("progress_path") else None
    def report(completed):
        if progress_path:
            progress_path.write_text(f"{completed}/{len(request['segments'])}")

    report(0)
    with redirect_stdout(sys.stderr):
        import numpy as np
        import soundfile as sf
        import espeakng_loader
        from phonemizer.backend.espeak.wrapper import EspeakWrapper
        EspeakWrapper.set_library(espeakng_loader.get_library_path())
        EspeakWrapper.set_data_path(espeakng_loader.get_data_path())
        from kokoro import KPipeline

        started = time.perf_counter()
        pipeline = KPipeline(lang_code={"es": "e", "en-US": "a", "en-GB": "b"}[request["language"]],
                             repo_id="hexgrad/Kokoro-82M")
        load_seconds = time.perf_counter() - started
        started = time.perf_counter()
        pieces = []
        for index, segment in enumerate(request["segments"], 1):
            generated = [np.asarray(audio, dtype=np.float32)
                         for _, _, audio in pipeline(segment, voice=request["voice"],
                                                      speed=request["speed"])]
            if not generated:
                raise ValueError("Un segmento no produjo audio")
            pieces.extend(generated)
            report(index)
        audio = np.concatenate(pieces)
        if not audio.size or not np.isfinite(audio).all():
            raise ValueError("Audio vacío o con valores no finitos")
        sf.write(request["output"], audio, 24000, subtype="PCM_16")
        synthesis_seconds = time.perf_counter() - started
        ref = Path(os.environ["HF_HOME"]) / "hub/models--hexgrad--Kokoro-82M/refs/main"
        revision = ref.read_text().strip() if ref.is_file() else None
        try:
            backend = str(next(pipeline.model.parameters()).device)
        except (AttributeError, StopIteration):
            backend = "desconocido"
        metadata = {"model": "hexgrad/Kokoro-82M",
                    "model_revision": revision,
                    "versions": {name: version(name) for name in ("kokoro", "torch", "soundfile")},
                    "load_seconds": load_seconds, "synthesis_seconds": synthesis_seconds,
                    "rtf": synthesis_seconds / (audio.size / 24000),
                    "backend_observed": backend}
    print(json.dumps(metadata))


if __name__ == "__main__":
    main()
