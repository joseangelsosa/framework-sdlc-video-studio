"""Perfiles locales de comportamiento para la creación con una IA externa."""
import json
from pathlib import Path
import re
import tempfile
from uuid import uuid4

PROFILE_FILE = Path(__file__).resolve().parent.parent / ".video-studio" / "prompt-profiles.json"
VISUAL_GUIDANCE = """Revisa toda la grabación disponible antes de elegir visuales. Prioriza capturas
del vídeo original cuando una diapositiva, pantalla, documento o diagrama aporte información.
Usa clips del original cuando el movimiento explique una acción. Evita las galerías de participantes
y las imágenes de personas de la llamada, salvo petición expresa o valor informativo directo.
En resúmenes de reuniones o de información para compartir, si lo hablado carece de un visual útil,
crea un esquema o diagrama claro basado en las decisiones, relaciones o pasos realmente mencionados.
Usa pocas etiquetas legibles y no inventes datos, acuerdos ni relaciones."""
GENERAL_INSTRUCTIONS = """Usa recursos visuales que expliquen el contenido y tengan relación directa con cada segmento.
Respeta los recursos aportados y las instrucciones específicas del perfil.
Si el vídeo está vinculado a una empresa y la marca está clara, considera su logo en las cortinillas cuando encaje.
Usa únicamente un logo aportado o identificado con claridad. Si la empresa parece relevante pero el logo es incierto,
pídeme el logo o busca una fuente oficial si puedes navegar. Muéstrame el candidato y su fuente y espera mi validación
antes de usarlo. Si no se valida, usa una cortinilla neutra. Evita inventar o reconstruir logotipos.
""" + VISUAL_GUIDANCE
VISUAL_POLICIES = {
    "original": {
        "title": "Priorizar el vídeo original (recomendado)",
        "instructions": """Para cada segmento busca primero material útil en la grabación.
Usa capture y at_seconds para pantallas, documentos y detalles estáticos. Usa video para acciones y movimiento.
Revisa toda la grabación antes de proponer una imagen nueva. Aprovecha también las referencias aportadas.
Para resúmenes de reunión o información a compartir, crea los esquemas informativos descritos
en las instrucciones generales cuando no haya una captura útil. Para otras imágenes nuevas,
pregúntame si autorizo generarlas y espera mi respuesta.
La prioridad visual prevalece sobre sugerencias distintas del perfil.""",
    },
    "generated": {
        "title": "Generar imágenes cuando aporten valor",
        "instructions": """Genera e incluye imágenes nuevas para explicar conceptos sin un visual útil en la grabación.
Usa las referencias aportadas como apoyo. Prioriza capture cuando una pantalla, documento o diagrama real aporte información y video
cuando el movimiento sea necesario. Para resúmenes de reunión crea esquemas fieles cuando
la información hablada no tenga una representación útil en la grabación.
No inventes pantallas, datos ni logotipos. La prioridad visual prevalece sobre sugerencias distintas del perfil.""",
    },
}
BUILTINS = (
    ("demo-corta", "Demo corta", "session", "Elige una sola tarea principal. Abre con el resultado, conserva los momentos visuales imprescindibles y elimina esperas. Usa capturas para explicar detalles estáticos."),
    ("demo-larga", "Demo larga", "session", "Organiza la demo en capítulos y conserva las acciones completas, sus resultados y las excepciones útiles. Usa vídeo para secuencias de acciones y capturas para detalles de interfaz."),
    ("formacion", "Sesión de formación", "session", "Ordena por objetivos de aprendizaje. Conserva demostraciones paso a paso, definiciones y ejemplos. Usa capturas para señalar conceptos y narración para conectar pasos."),
    ("reunion", "Resumen de reunión", "session", "Prioriza decisiones, acuerdos, responsables, fechas y asuntos pendientes. Captura las pantallas informativas compartidas. Para el contenido hablado sin apoyo visual útil, crea esquemas de decisiones, relaciones o próximos pasos. Evita mostrar a los participantes, saludos y conversaciones repetidas. No inventes acuerdos."),
    ("imagenes", "Vídeo desde imágenes y guion", "images", "Construye una historia visual con escenas coherentes. Describe una imagen útil por bloque y escribe el texto exacto de la narración. Mantén un estilo visual consistente."),
    ("grabacion", "Resumen de grabación larga", "session", "Identifica temas y momentos clave de toda la grabación. Resume cada tema con contexto y conclusiones. Usa clips para evidencias y capturas para información estable. Si se comparte información verbal sin visual útil, crea esquemas fieles al contenido."),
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


def with_instructions(profile, contract_prompt, visual_policy=None):
    p = validate_profile(profile)
    visual = ""
    if visual_policy is not None:
        policy = VISUAL_POLICIES[visual_policy]
        visual = "\n\nPrioridad visual · " + policy["title"] + "\n" + policy["instructions"]
    return ("Instrucciones generales de Video Studio\n" + GENERAL_INSTRUCTIONS +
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
