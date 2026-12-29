"""Archivos personales de la aplicación y valores incluidos en la distribución."""
import json
import os
from pathlib import Path
import sys
import tempfile

DEFAULTS = Path(__file__).with_name("defaults")


def config_directory():
    override = os.environ.get("VIDEO_STUDIO_CONFIG_DIR")
    if override:
        return Path(override).expanduser()
    if sys.platform == "darwin":
        return Path.home() / "Library/Application Support/Video Studio"
    return Path(os.environ.get("XDG_CONFIG_HOME", str(Path.home() / ".config"))) / "video-studio"


def read_default(name):
    return json.loads((DEFAULTS / name).read_text(encoding="utf-8"))


def initialize(directory=None, legacy_profiles=None):
    """Copia únicamente archivos ausentes; nunca reemplaza una personalización."""
    directory = Path(directory) if directory is not None else config_directory()
    legacy = (Path(legacy_profiles) if legacy_profiles is not None else
              Path(__file__).resolve().parent.parent / ".video-studio/prompt-profiles.json")
    for source in DEFAULTS.rglob("*.json"):
        relative = source.relative_to(DEFAULTS)
        destination = directory / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        origin = legacy if str(relative) == "prompt-profiles.json" and legacy.is_file() else source
        if destination.exists():
            continue
        temp = None
        try:
            with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as target:
                temp = Path(target.name)
                target.write(origin.read_bytes())
            os.link(temp, destination)
        except FileExistsError:
            pass
        finally:
            if temp:
                temp.unlink(missing_ok=True)
    return directory


def read(name, directory=None):
    directory = Path(directory) if directory is not None else config_directory()
    path = directory / name
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ValueError(f"No se pudo leer {path}: {exc}") from exc


def write(name, data, directory=None):
    directory = Path(directory) if directory is not None else config_directory()
    path = directory / name
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n", dir=path.parent, delete=False) as stream:
            temp = Path(stream.name)
            json.dump(data, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        temp.replace(path)
    finally:
        if temp:
            temp.unlink(missing_ok=True)


def merge(default, personal):
    """Las claves añadidas por una versión nueva tienen respaldo sin alterar el archivo."""
    if isinstance(default, dict) and isinstance(personal, dict):
        return {key: merge(value, personal[key]) if key in personal else value
                for key, value in default.items()} | {
                    key: value for key, value in personal.items() if key not in default}
    return personal


def settings(directory=None):
    data = read("settings.json", directory)
    if not isinstance(data, dict):
        raise ValueError("Configuración local inválida")
    data = merge(read_default("settings.json"), data)
    validate_settings(data)
    return data


def validate_settings(data):
    from video_studio.render import RESOLUTIONS
    from video_studio.fade_colors import valid_color
    if data["theme"] not in ("dark", "light") or data["language"] not in ("es", "en"):
        raise ValueError("Tema o idioma inválido")
    tools, p, prep = data["tools"], data["new_project"], data["preparation"]
    if not isinstance(tools, dict) or any(not isinstance(tools.get(k), str) or not tools[k].strip()
                                          for k in ("ffmpeg", "ffprobe", "kokoro_python")):
        raise ValueError("Rutas de herramientas inválidas")
    paths = data.get("paths")
    if not isinstance(paths, dict) or any(not isinstance(paths.get(k), str) or not paths[k].strip()
                                          for k in ("projects", "exports")):
        raise ValueError("Carpetas predeterminadas inválidas")
    if not isinstance(p, dict) or p["resolution"] not in RESOLUTIONS or type(p["scale"]) is not int or not 1 <= p["scale"] <= 160:
        raise ValueError("Resolución o escala inválida")
    if any(type(p[k]) is not bool for k in ("music_enabled", "subtitles_enabled", "video_enabled")):
        raise ValueError("Activación de pistas inválida")
    if any(type(p[k]) not in (int, float) or not 0 <= p[k] <= 1
           for k in ("voice_volume", "music_volume", "video_volume", "subtitle_opacity")):
        raise ValueError("Nivel inválido")
    if (not valid_color(p["start_color"]) or not valid_color(p["end_color"])
            or p["subtitle_color"] not in ("black", "white") or type(p["subtitle_size"]) not in (int, float)
            or not 2 <= p["subtitle_size"] <= 8 or not isinstance(p["narration_defaults"], dict)):
        raise ValueError("Configuración de proyecto inválida")
    from video_studio.narration import valid_voice_defaults
    if not valid_voice_defaults(p["narration_defaults"]):
        raise ValueError("Voz predeterminada inválida")
    if (not isinstance(prep, dict) or prep["visual_policy"] not in ("original", "generated")
            or any(not isinstance(prep[k], str) or not prep[k] for k in ("image_profile", "session_profile"))):
        raise ValueError("Preparación predeterminada inválida")
    return data


def merge_settings_changes(previous, updated, current):
    """Conserva cambios de otras pestañas y detecta ediciones incompatibles."""
    if updated == previous:
        return current
    if isinstance(previous, dict) and isinstance(updated, dict) and isinstance(current, dict):
        result = dict(current)
        for key in previous.keys() | updated.keys():
            if key not in updated:
                if key in current and current[key] != previous[key]:
                    raise ValueError("La configuración cambió en otra pestaña. Vuelve a abrirla.")
                result.pop(key, None)
            elif key not in previous:
                if key in current and current[key] != updated[key]:
                    raise ValueError("La configuración cambió en otra pestaña. Vuelve a abrirla.")
                result[key] = updated[key]
            else:
                result[key] = merge_settings_changes(previous[key], updated[key], current.get(key))
        return result
    if current != previous and current != updated:
        raise ValueError("La configuración cambió en otra pestaña. Vuelve a abrirla.")
    return updated


def save_settings(data, directory=None, previous=None):
    if previous is not None:
        data = merge_settings_changes(previous, data, settings(directory))
    validate_settings(data)
    write("settings.json", data, directory)
    return data


def prompt_settings():
    data = read("prompts.json")
    if not isinstance(data, dict):
        raise ValueError("Prompts locales inválidos")
    result = merge(read_default("prompts.json"), data)
    if any(not isinstance(result.get(key), str) or not result[key].strip()
           for key in ("general", "visual_guidance", "images", "session_legacy",
                       "session_metadata", "session_mixed")):
        raise ValueError("Instrucciones locales inválidas")
    policies = result.get("visual_policies")
    if not isinstance(policies, dict) or any(
        not isinstance(policies.get(key), dict) or any(
            not isinstance(policies[key].get(field), str) or not policies[key][field].strip()
            for field in ("title", "instructions")) for key in ("original", "generated")
    ):
        raise ValueError("Prioridades visuales inválidas")
    return result


def new_project(project, preferences):
    """Aplica preferencias solo al crear; nunca al abrir un proyecto guardado."""
    from copy import deepcopy
    p = preferences["new_project"]
    for key in ("voice_volume", "music_volume", "video_volume", "music_enabled", "subtitles_enabled",
                "video_enabled", "start_color", "end_color", "subtitle_size", "subtitle_color",
                "subtitle_opacity", "narration_defaults"):
        if key != "narration_defaults" or not project.narration_defaults:
            setattr(project, key, deepcopy(p[key]))
    return project


def language_catalog(language):
    if language not in ("es", "en"):
        raise ValueError("Idioma inválido")
    name = f"languages/{language}.json"
    default = read_default(name)
    path = config_directory() / name
    data = read(name) if path.exists() else default
    if not isinstance(data, dict) or not isinstance(data.get("labels", {}), dict) or not isinstance(data.get("help", {}), dict):
        raise ValueError("Catálogo de idioma inválido")
    result = merge(default, data)
    if any(not isinstance(k, str) or not isinstance(v, str) for k, v in result["labels"].items()):
        raise ValueError("Etiquetas de idioma inválidas")
    if any(not isinstance(item, dict) or any(
        not isinstance(item.get(field), str) or not item[field].strip()
        for field in ("title", "category", "body")) for item in result["help"].values()):
        raise ValueError("Ayuda traducida inválida")
    return result


def ai_connection(directory=None):
    """Configuración de conexión local, independiente de proyectos y perfiles."""
    location = Path(directory) if directory is not None else config_directory()
    if not (location / "ai-connection.json").exists():
        return read_default("ai-connection.json")
    data = read("ai-connection.json", directory)
    if not isinstance(data, dict):
        raise ValueError("Configuración de IA inválida.")
    result = merge(read_default("ai-connection.json"), data)
    if (any(not isinstance(result[key], str) for key in
            ("mode", "base_url", "responses_path", "containers_path", "auth_header", "key", "model"))
            or result["mode"] not in ("direct", "corporate")
            or type(result["bearer"]) is not bool
            or not isinstance(result["models"], list)
            or any(not isinstance(model, str) or not model.strip() for model in result["models"])):
        raise ValueError("Configuración de IA inválida.")
    if not result["models"] and result["model"]:
        result["models"] = [result["model"]]
    return result


def validate_ai_connection(data):
    from video_studio.openai_creation import OpenAICreation

    models = data.get("models", [])
    if not isinstance(models, list) or any(not isinstance(model, str) or not model.strip() for model in models):
        raise ValueError("Lista de modelos inválida.")
    data = {**data, "models": list(dict.fromkeys(model.strip() for model in models))}
    if data["models"]:
        data["model"] = data["models"][0]
    if data["mode"] not in ("direct", "corporate"):
        raise ValueError("Modo de conexión inválido.")
    if data["mode"] == "corporate" and any(data[field] for field in ("base_url", "key", "model")):
        if not all(data[field] for field in ("base_url", "key", "model")):
            raise ValueError("Completa la URL, la clave y el modelo de IA.")
        OpenAICreation(key=data["key"], model=data["model"], base_url=data["base_url"],
                       responses_path=data["responses_path"], containers_path=data["containers_path"],
                       auth_header=data["auth_header"], bearer=data["bearer"])
    return data


def save_ai_connection(data, directory=None):
    data = validate_ai_connection(data)
    # write usa un archivo temporal privado y sustitución atómica.
    write("ai-connection.json", data, directory)


def ai_connection_snapshot(directory=None):
    location = Path(directory) if directory is not None else config_directory()
    path = location / "ai-connection.json"
    return path.read_bytes() if path.exists() else None


def save_preferences_with_ai(preferences, connection, persist, directory=None,
                             previous_connection=None, snapshot=None):
    """Guarda la conexión antes de confirmar preferencias y la restaura si fallan."""
    location = Path(directory) if directory is not None else config_directory()
    path = location / "ai-connection.json"
    connection = validate_ai_connection(connection)
    if previous_connection is None:
        previous_connection = ai_connection(directory)
    if connection == previous_connection:
        return persist(preferences)
    previous = ai_connection_snapshot(directory)
    try:
        current = ai_connection(directory)
    except ValueError:
        if previous != snapshot:
            raise ValueError("La conexión cambió en otra pestaña. Vuelve a abrir la configuración.")
        current = previous_connection
    connection = validate_ai_connection(merge_settings_changes(previous_connection, connection, current))
    if connection == current and previous == snapshot:
        return persist(preferences)
    save_ai_connection(connection, directory)
    written = (json.dumps(connection, ensure_ascii=False, indent=2) + "\n").encode("utf-8")

    def restore():
        try:
            actual = ai_connection_snapshot(directory)
        except OSError as exc:
            raise OSError("No se pudo comprobar la conexión tras fallar el guardado.") from exc
        if actual != written:
            raise OSError("La conexión cambió durante el guardado. Se conserva el cambio más reciente.")
        try:
            if previous is None:
                path.unlink(missing_ok=True)
            else:
                temp = None
                try:
                    with tempfile.NamedTemporaryFile(dir=location, delete=False) as stream:
                        temp = Path(stream.name)
                        stream.write(previous)
                    temp.replace(path)
                finally:
                    if temp:
                        temp.unlink(missing_ok=True)
        except OSError as exc:
            raise OSError("No se pudo restaurar la conexión de IA tras fallar el guardado.") from exc

    try:
        saved = persist(preferences)
    except Exception:
        restore()
        raise
    if not saved:
        restore()
    return saved
