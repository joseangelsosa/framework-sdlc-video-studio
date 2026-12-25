"""Perfiles locales de comportamiento para la creación con una IA externa."""
import json
from pathlib import Path
import re
import tempfile
from uuid import uuid4

PROFILE_FILE = Path(__file__).resolve().parent.parent / ".video-studio" / "prompt-profiles.json"
BUILTINS = (
    ("demo-corta", "Demo corta", "session", "Elige una sola tarea principal. Abre con el resultado, conserva los momentos visuales imprescindibles y elimina esperas. Usa capturas para explicar detalles estáticos."),
    ("demo-larga", "Demo larga", "session", "Organiza la demo en capítulos y conserva las acciones completas, sus resultados y las excepciones útiles. Usa vídeo para secuencias de acciones y capturas para detalles de interfaz."),
    ("formacion", "Sesión de formación", "session", "Ordena por objetivos de aprendizaje. Conserva demostraciones paso a paso, definiciones y ejemplos. Usa capturas para señalar conceptos y narración para conectar pasos."),
    ("reunion", "Resumen de reunión", "session", "Prioriza decisiones, acuerdos, responsables, fechas y asuntos pendientes. Conserva citas claras cuando aporten contexto. Evita saludos y conversaciones repetidas. No inventes acuerdos."),
    ("imagenes", "Vídeo desde imágenes y guion", "images", "Construye una historia visual con escenas coherentes. Describe una imagen útil por bloque y escribe el texto exacto de la narración. Mantén un estilo visual consistente."),
    ("grabacion", "Resumen de grabación larga", "session", "Identifica temas y momentos clave de toda la grabación. Resume cada tema con contexto y conclusiones. Usa clips para evidencias y capturas para información estable."),
    ("guia", "Guía paso a paso", "session", "Identifica requisitos, acciones ordenadas y resultado de cada paso. Conserva vídeo cuando el movimiento sea necesario y captura la pantalla estable al terminar cada acción."),
)


def defaults():
    return {key: {"id": key, "title": title, "mode": mode, "instructions": instructions}
            for key, title, mode, instructions in BUILTINS}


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


def load_profiles(path=PROFILE_FILE):
    result = defaults()
    path = Path(path)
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


def save_profiles(profiles, path=PROFILE_FILE):
    path = Path(path)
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


def with_instructions(profile, contract_prompt):
    p = validate_profile(profile)
    return ("Perfil de comportamiento " + p["title"] + "\n" + p["instructions"] +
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
