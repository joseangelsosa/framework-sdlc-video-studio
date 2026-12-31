"""Operaciones de sesión compartiendo los contratos y motores de Video Studio."""
from contextlib import contextmanager
from copy import deepcopy
from pathlib import Path
import tempfile

from video_studio import app_settings, content, music, narration
from video_studio.edit_history import EditHistory
from video_studio.editor_session import new_session, current_editor, current_hash
from video_studio.image_track import add_curtain
from video_studio.project import Project, store_asset
from video_studio.project_files import SessionWorkspace, editor_state, new_root, read_archive, write_archive
from video_studio.render import audio_duration
from uuid import uuid4
from video_studio.timeline import editor_clips, frames, resize_automatic
from video_studio.video_clips import insert_video


class ModernSession:
    def __init__(self):
        self.state = new_session()
        self.workspace = SessionWorkspace()
        self.history = EditHistory()
        self._jobs = 0
        self._closing = False

    @property
    def project(self):
        return self.state["project"]

    @property
    def root(self):
        return self.state["root"]

    @property
    def busy(self):
        return self._jobs > 0

    @contextmanager
    def operation(self):
        self._jobs += 1
        try:
            yield
        finally:
            self._jobs -= 1
            if self._closing and not self._jobs:
                self.workspace.close()

    def activate(self, project, root, values=None, saved=False):
        previous = self.root
        self.state = new_session()
        self.state.update(project=project, root=root, track_token=uuid4().hex)
        if values:
            self.state.update(values)
        else:
            self.state["selected"] = project.scenes[0].id if project.scenes else None
        self.history.reset(project)
        if saved:
            self.state["saved_hash"] = current_hash(self.state)
        self.persist()
        if previous:
            self.workspace.release(previous)

    def create(self, title="Mi vídeo", guided=False, preferences=None):
        if self.busy:
            raise ValueError("Espera a que termine la operación")
        project = content.create_default_project(title) if guided else Project(title, clips=[])
        values = None
        if preferences:
            app_settings.new_project(project, preferences)
            defaults = preferences["new_project"]
            values = editor_state(project, project.scenes[0].id if project.scenes else None,
                                  scale=defaults["scale"], resolution=defaults["resolution"])
        self.activate(project, new_root(self.workspace.path), values)

    def open(self, path):
        if self.busy:
            raise ValueError("Espera a que termine la operación")
        project, root, values = read_archive(path, self.workspace.path)
        self.activate(project, root, values, saved=True)

    def persist(self):
        if self.project:
            self.project.save(self.root, current_editor(self.state))

    def changed(self, label, icon="edit"):
        if self.project:
            self.history.record(self.project, label, icon)
            self.persist()

    def save(self, path, overwrite=False):
        if not self.project:
            raise ValueError("Abre un proyecto")
        target = write_archive(self.project, self.root, current_editor(self.state), path, overwrite)
        self.state["save_path"] = target
        self.state["saved_hash"] = current_hash(self.state)
        return target

    def select(self, ids, primary=None):
        clips = {c.id: c for c in editor_clips(self.project)} if self.project else {}
        self.state["selected_ids"] = [i for i in ids if i in clips]
        clip = clips.get(primary)
        self.state["selected"] = clip.scene_id if clip and primary in self.state["selected_ids"] else None

    def scene(self):
        return next((s for s in self.project.scenes if s.id == self.state["selected"]), None) if self.project else None

    def add_block(self):
        scene = content.add_content_scene(self.project)
        self.state.update(selected=scene.id, selected_ids=[])
        self.changed("Añadir bloque", "add")
        return scene

    def import_scene(self, scene, kind, filename, data, ffprobe):
        draft = deepcopy(scene)
        store_asset(self.root, draft, kind, filename, data)
        if kind == "audio":
            duration = audio_duration(self.root / draft.audio, ffprobe)
            if draft.narration_target_frames and frames(duration) > draft.narration_target_frames:
                raise ValueError("La narración supera el intervalo reservado")
            draft.narration = {"imported": True, "duration_seconds": duration}
            if not draft.narration_target_frames:
                resize_automatic(self.project, scene.id, frames(duration))
            scene.narration = draft.narration
            scene.subtitle_cues = None
            scene.subtitle_extensions.clear()
            scene.subtitle_breaks.clear()
            scene.subtitle_positions.clear()
        setattr(scene, kind, getattr(draft, kind))
        if kind == "image":
            scene.pending_image = ""
        self.changed("Importar " + kind)

    def import_image(self, filename, data, frame=None):
        frame = self.project.playhead_frame if frame is None else frame
        scene, clip = add_curtain(self.project, self.root, frame, filename, data)
        self.select([clip.id], clip.id)
        self.changed("Añadir imagen", "image")
        return scene

    def import_video(self, filename, data, ffprobe, frame=None, capture=False):
        suffix = Path(filename).suffix.lower()
        if suffix not in (".mp4", ".mov", ".webm", ".mkv", ".m4v") or not data:
            raise ValueError("Vídeo incompatible")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / ("video" + suffix)
            path.write_bytes(data)
            scene, clip = insert_video(self.project, self.root, path, self.project.playhead_frame if frame is None else frame, ffprobe, capture=capture)
        self.select([clip.id], clip.id)
        self.changed("Añadir vídeo", "movie")
        return scene

    def import_music(self, filename, data, ffprobe):
        music.set_music(self.project, music.store_audio(self.root, filename, data, ffprobe))
        self.changed("Música", "music_note")

    def undo(self, index):
        if self.project and self.history.restore(self.project, index):
            self.state.update(selected=None, selected_ids=[])
            self.persist()

    def close(self):
        self._closing = True
        if not self.busy:
            self.workspace.close()
