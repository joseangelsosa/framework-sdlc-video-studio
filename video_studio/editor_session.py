"""Estado de sesión y comparación del montaje, independientes de la interfaz."""
from dataclasses import asdict
import hashlib
import json

from video_studio.project_files import editor_state, snapshot


def new_session():
    return {"project": None, "root": None, "selected": None, "selected_ids": [], "busy": False,
            "preview_hash": None, "preview": None, "scale": 70, "generating": None, "track_token": "",
            "saved_hash": None, "save_path": None, "closing": False, "resolution": "720p",
            "autoplay_preview": False}


def fingerprint(project):
    content = asdict(project)
    content.pop("playhead_frame", None)
    return hashlib.sha256(json.dumps(content, sort_keys=True).encode()).hexdigest()


def current_editor(state):
    return editor_state(state["project"], state["selected"], state["selected_ids"], state["scale"],
                        state["resolution"])


def current_hash(state):
    if state["project"] is None:
        return None
    data = snapshot(state["project"], current_editor(state))
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def is_dirty(state):
    return state["project"] is not None and current_hash(state) != state["saved_hash"]
