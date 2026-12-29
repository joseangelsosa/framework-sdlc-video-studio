"""Perfiles locales de comportamiento para la creación con una IA externa."""
import json
from pathlib import Path
import re
import tempfile
from uuid import uuid4

from video_studio import app_settings

PROFILE_FILE = app_settings.config_directory() / "prompt-profiles.json"
GENERAL_INSTRUCTIONS = app_settings.read_default("prompts.json")["general"]
VISUAL_GUIDANCE = app_settings.read_default("prompts.json")["visual_guidance"]
VISUAL_POLICIES = app_settings.read_default("prompts.json")["visual_policies"]


def instructions():
    path = app_settings.config_directory() / "prompts.json"
    if path.exists():
        try:
            return app_settings.prompt_settings()
        except ValueError:
            # La interfaz avisa del archivo inválido y conserva el original.
            pass
    return app_settings.read_default("prompts.json")


def defaults():
    return {p["id"]: p for p in app_settings.read_default("prompt-profiles.json")}


def validate_profile(profile):
    if not isinstance(profile, dict):
        raise ValueError("Perfil inválido")
    key, title, mode, instructions = (profile.get(k) for k in ("id", "title", "mode", "instructions"))
    if (not isinstance(key, str) or not re.fullmatch(r"[a-z0-9-]{1,64}", key)
            or not isinstance(title, str) or not 1 <= len(title.strip()) <= 100
            or mode not in ("images", "session") or not isinstance(instructions, str)
            or not 1 <= len(instructions.strip()) <= 16000):
        raise ValueError("Datos de perfil inválidos")
    return dict(id=key, title=title.strip(), mode=mode, instructions=instructions.strip())


def load_profiles(path=None):
    result = defaults()
    path = Path(path) if path is not None else app_settings.config_directory() / "prompt-profiles.json"
    if path.exists():
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            raise ValueError("Catálogo de perfiles inválido")
        for item in data:
            profile = validate_profile(item)
            if profile["id"] in result and profile["mode"] != result[profile["id"]]["mode"]:
                raise ValueError("El tipo de un perfil incluido no se puede cambiar")
            result[profile["id"]] = profile
    return result


def save_profiles(profiles, path=None):
    path = Path(path) if path is not None else app_settings.config_directory() / "prompt-profiles.json"
    checked = [validate_profile(p) for p in profiles.values()]
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as stream:
        temp = Path(stream.name)
        json.dump(checked, stream, ensure_ascii=False, indent=2)
    try:
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def new_profile(title, mode, instructions):
    return validate_profile(dict(id=uuid4().hex, title=title, mode=mode, instructions=instructions))


def import_profile(data):
    if not isinstance(data, dict) or data.get("format") != "video-studio-prompt-profile" or data.get("version") != 1:
        raise ValueError("Archivo de perfil incompatible")
    p = validate_profile(data.get("profile"))
    return new_profile(p["title"], p["mode"], p["instructions"])


def export_profile(profile):
    return json.dumps({"format": "video-studio-prompt-profile", "version": 1,
                       "profile": validate_profile(profile)}, ensure_ascii=False, indent=2).encode()


def with_instructions(profile, contract_prompt, visual_policy=None):
    p = validate_profile(profile)
    texts = instructions()
    visual = ""
    if visual_policy is not None:
        policy = texts["visual_policies"][visual_policy]
        visual = "\n\nPrioridad visual · " + policy["title"] + "\n" + policy["instructions"]
    return ("Instrucciones generales de Video Studio\n" + texts["general"] + "\n" + texts["visual_guidance"] +
            "\n\nInstrucciones específicas del perfil · " + p["title"] + "\n" + p["instructions"] +
            visual +
            "\n\nAplica estas instrucciones dentro del siguiente contrato de Video Studio. "
            "Conserva sus campos y reglas de intercambio.\n\n" + contract_prompt)


def copy_profile(profile, existing):
    """Crea un perfil independiente con un nombre que no se repite."""
    item = validate_profile(profile)
    titles = {p["title"] for p in existing.values()}
    title = item["title"][:90] + " copia"
    number = 2
    while title in titles:
        title = item["title"][:85] + " copia " + str(number)
        number += 1
    return new_profile(title, item["mode"], item["instructions"])
