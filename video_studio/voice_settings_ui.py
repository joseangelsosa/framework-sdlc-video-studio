"""Controles compartidos de voz automática por idioma."""
from nicegui import ui

from video_studio import narration

LANGUAGE_NAMES = {"es": "Español", "en-US": "Inglés de EE. UU.", "en-GB": "Inglés del Reino Unido"}
VOICE_LABELS = {"es": "Voz en español", "en-US": "Voz en inglés de EE. UU.", "en-GB": "Voz en inglés del Reino Unido"}


class AutomaticVoices:
    def __init__(self):
        self.controls = {}
        with ui.column().classes("w-full gap-3") as self.container:
            ui.label("Voces por idioma").classes("font-semibold")
            self.variant = ui.select({"en-US": LANGUAGE_NAMES["en-US"], "en-GB": LANGUAGE_NAMES["en-GB"]},
                                     value="en-US", label="Variante de inglés").classes("w-full")
            for lang, name in LANGUAGE_NAMES.items():
                with ui.column().classes("w-full gap-1"):
                    ui.label(name).classes("font-medium")
                    voice = ui.select(list(narration.VOICES[lang]), label=VOICE_LABELS[lang]).classes("w-full")
                    speed = ui.number("Velocidad", min=0.5, max=2, step=0.1).classes("w-full")
                    self.controls[lang] = (voice, speed)
        self.load({})

    def load(self, defaults):
        values = narration.voice_preferences(defaults)
        self.variant.value = values["english_variant"]
        for lang, (voice, speed) in self.controls.items():
            voice.value = values["voices"][lang]["voice"]
            speed.value = values["voices"][lang]["speed"]

    def read(self):
        return {"english_variant": self.variant.value, "voices": {
            lang: {"voice": voice.value, "speed": speed.value}
            for lang, (voice, speed) in self.controls.items()}}


class FixedVoiceDraft:
    """Conserva la voz fija al alternar entre idiomas y detección automática."""
    def __init__(self, automatic, voice, speed, language="auto"):
        self.automatic, self.voice, self.speed = automatic, voice, speed
        self.language = language

    def change(self, language):
        if self.language in narration.VOICES:
            voice, speed = self.automatic.controls[self.language]
            voice.value, speed.value = self.voice.value, self.speed.value
        self.language = language
        selected = language if language in narration.VOICES else "es"
        voice, speed = self.automatic.controls[selected]
        self.voice.set_options(list(narration.VOICES[selected]), value=voice.value)
        self.speed.value = speed.value
