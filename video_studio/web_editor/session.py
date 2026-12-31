"""Adaptación del editor visual a los contratos de montaje existentes."""
from dataclasses import asdict
from pathlib import Path
from urllib.parse import quote
from copy import deepcopy
import array
import subprocess
from uuid import uuid4

from video_studio.modern_session import ModernSession
from video_studio.editor_session import is_dirty
from video_studio.editor_session import fingerprint
from video_studio import app_settings, narration
from video_studio.project import asset_path
from video_studio.timeline import editor_clips, edit_clip, delete_clips
from video_studio.ripple import move_with_feedback, toggle_link, toggle_subtitle_link
from video_studio.clip_splitting import split_clips
from video_studio.video_range import set_automatic, set_boundary, current_bounds, montage_end
from video_studio.video_clips import dissolve_key, dissolve_enabled
from video_studio.operation_catalog import describe
from video_studio.subtitles import (Cue, source_duration, validate_cues, scene_cues, display_cues,
    split_display_cue, join_display_cues, validate_display, place_display_cue, place_display_group)


class WebSession:
    def __init__(self):
        app_settings.initialize()
        self.editor = ModernSession()
        self.preferences = app_settings.settings()
        self.peaks = {}
        self.resource_token = None
        self.visibility = dict(voice=True, music=True, video_audio=True, subtitle=True)

    @property
    def project(self):
        return self.editor.project

    def clip(self, key):
        return next(c for c in editor_clips(self.project) if c.id == key)

    @staticmethod
    def detach(project, ids):
        clips = {c.id: c for c in editor_clips(project)}
        if not ids or any(key not in clips for key in ids):
            raise ValueError("Selección inválida")
        scenes = {clips[key].scene_id for key in ids}
        for scene in project.scenes:
            if scene.id in scenes:
                scene.linked = False
        for key in ids:
            clip = clips[key]
            if clip.kind in ("audio", "subtitle"):
                voice_id = key.removeprefix("subtitle:")
                for voice in project.clips:
                    if voice.id == voice_id:
                        voice.subtitle_linked = False
        project.block_links = [pair for pair in project.block_links if not scenes.intersection(pair)]

    def require_replacement(self, token=None, discard=False):
        current = self.editor.state["track_token"]
        if token is not None and token != current:
            raise ValueError("La sesión ha cambiado. Reintenta la apertura.")
        if self.project and is_dirty(self.editor.state) and not (discard and token == current):
            raise ValueError("Guarda o confirma el descarte del proyecto actual.")

    def preferences_view(self):
        prefs = self.preferences
        new = prefs["new_project"]
        return dict(theme="Claro" if prefs["theme"] == "light" else "Oscuro",
                    uiLanguage=prefs["language"].upper(), ffmpeg=prefs["tools"]["ffmpeg"],
                    ffprobe=prefs["tools"]["ffprobe"], python=prefs["tools"]["kokoro_python"],
                    projectsPath=prefs["paths"]["projects"], exportsPath=prefs["paths"]["exports"],
                    imageProfile=prefs["preparation"]["image_profile"],
                    sessionProfile=prefs["preparation"]["session_profile"], policy=prefs["preparation"]["visual_policy"],
                    resolution=new["resolution"], scale=new["scale"], startColor=new["start_color"], endColor=new["end_color"],
                    voiceVolume=round(new["voice_volume"]*100), musicVolume=round(new["music_volume"]*100),
                    videoVolume=round(new["video_volume"]*100), musicEnabled=new["music_enabled"],
                    videoEnabled=new["video_enabled"], subEnabled=new["subtitles_enabled"],
                    subSize=new["subtitle_size"], subColor="Negro" if new["subtitle_color"] == "black" else "Blanco",
                    subOpacity=round(new["subtitle_opacity"]*100))

    def state(self):
        token = self.editor.state["track_token"]
        if token != self.resource_token:
            self.peaks.clear()
            self.resource_token = token
        p = self.project
        config = {"settings": self.preferences_view(), "language": {"uiLanguage": self.preferences["language"].upper()}}
        if not p:
            return dict(token=None, revision=None, scale=None, title="Sin proyecto", clips=[], assets=[], selected=[], history=[], cursor=0,
                        head=0, bounds=[0, 0], automatic=True, config=config, visible={}, subtitles={}, subtitleDisplay=[], dirty=False)
        scenes = {s.id: s for s in p.scenes}
        rows, assets, subtitles = [], {}, {}
        for c in editor_clips(p):
            scene = scenes.get(c.scene_id)
            kind = {"audio": "voice", "video": "image"}.get(c.kind, c.kind)
            ref = (p.music.get("file") if c.kind == "music" else
                   getattr(scene, {"image":"image", "video":"video", "audio":"audio",
                                   "video_audio":"video", "subtitle":"audio"}.get(c.kind, ""), ""))
            name = (p.music.get("title", "Música") if c.kind == "music" else
                    (scene.script if kind == "subtitle" else Path(ref).name if ref else "") if scene else "")
            name = name or {"image":"Visual", "voice":"Narración pendiente", "subtitle":"Subtítulos",
                            "video_audio":"Audio vídeo", "music":"Música"}.get(kind, kind)
            url = "/api/media/" + quote(c.id, safe="") + "?v=" + quote(ref, safe="") if ref else ""
            row = dict(id=c.id, type=kind, name=name[:100], start=c.start, end=c.end,
                       source=c.offset, group=c.scene_id or None, src=url,
                       thumbnail=("/api/thumbnail/" + quote(c.id, safe="") + "?v=" + quote(ref, safe="")) if kind == "image" and ref else "", media="video" if c.kind == "video" else "",
                       subLinked=getattr(c, "subtitle_linked", True), linked=bool(scene and scene.linked),
                       followsEnd=c.kind == "music" and c.automatic, script=scene.script if scene else "")
            if c.kind == "video_audio":
                controls = p.video_audio_controls.get(c.id, {})
                row.update(volume=round(controls.get("volume", 1)*100), enabled=controls.get("enabled", True))
            if kind in ("voice", "music", "video_audio") and ref:
                row["peaks"] = self.wave(ref, c.kind)
            if kind == "subtitle" and scene:
                subtitles[c.id] = dict(duration=(c.end-c.start)/30, offset=c.offset/30,
                    peaks=self.wave(ref, "audio") if ref else [],
                    cues=[dict(start=x.start/30, end=x.end/30, text=x.text,
                               tail=scene.subtitle_extensions.get(str(x.start), 0)
                               if x.end == c.offset+c.end-c.start else 0)
                          for x in scene_cues(scene, p.clips or [])])
            rows.append(row)
            if c.kind in ("image", "video", "audio", "music") and ref:
                assets[ref] = dict(id=c.id, name=name, type="image" if kind == "image" else "audio", src=url,
                                   thumbnail=row.get("thumbnail", ""))
        start, end = current_bounds(p)
        config.update(volumes=dict(voiceVolume=round(p.voice_volume*100), musicVolume=round(p.music_volume*100),
                                   videoVolume=round(p.video_volume*100), musicEnabled=p.music_enabled, videoEnabled=p.video_enabled),
                      subtitles=dict(subSize=p.subtitle_size, subColor="Negro" if p.subtitle_color == "black" else "Blanco",
                                     subOpacity=round(p.subtitle_opacity*100)),
                      title=dict(title=p.title), fades=dict(startColor=p.start_color, endColor=p.end_color),
                      pronunciation=dict(terms=[dict(term=k, reading=v) for k,v in p.pronunciations.items()]),
                      voice=narration.voice_preferences(p.narration_defaults))
        return dict(token=self.editor.state["track_token"], revision=fingerprint(p), scale=self.editor.state["scale"], title=p.title, clips=rows, assets=list(assets.values()), subtitles=subtitles,
                    subtitleDisplay=display_cues(p), dirty=is_dirty(self.editor.state),
                    selected=self.editor.state["selected_ids"], head=p.playhead_frame,
                    bounds=[start, end], automatic=p.video_auto is not False,
                    history=[a.label for a in self.editor.history.actions], cursor=self.editor.history.cursor,
                    visible=dict(image=True, **self.visibility), enabled=dict(music=p.music_enabled, video_audio=p.video_enabled,
                    subtitle=p.subtitles_enabled), config=config, links=p.block_links, dissolves=p.dissolves)

    def wave(self, ref, kind):
        if ref not in self.peaks:
            try:
                path = asset_path(self.editor.root, ref)
                data = subprocess.run([self.preferences["tools"]["ffmpeg"], "-v", "error", "-i", str(path),
                                       "-vn", "-ac", "1", "-ar", "1000", "-f", "s16le", "-"],
                                      capture_output=True, check=True, timeout=30).stdout
                samples = array.array("h", data)
                self.peaks[ref] = [min(1, max((abs(n) for n in samples[i:i+40]), default=0)/32768)
                                   for i in range(0, len(samples), 40)]
            except (OSError, ValueError, subprocess.SubprocessError):
                self.peaks[ref] = []
        return self.peaks[ref]

    def media(self, key):
        c = self.clip(key)
        s = next((s for s in self.project.scenes if s.id == c.scene_id), None)
        ref = (self.project.music.get("file") if c.kind == "music" else
               getattr(s, {"image":"image", "video":"video", "audio":"audio",
                           "video_audio":"video", "subtitle":"audio"}.get(c.kind, ""), ""))
        if not ref:
            raise ValueError("Recurso ausente")
        return asset_path(self.editor.root, ref)

    def action(self, name, data):
        project = self.project
        selected = self.editor.state["selected"]
        ids = self.editor.state["selected_ids"][:]
        frame = project.playhead_frame if project else None
        try:
            return self._action(name, data)
        except (ValueError, KeyError, TypeError, StopIteration, OSError, RuntimeError):
            if self.project is project:
                self.editor.state.update(selected=selected, selected_ids=ids)
                if project:
                    project.playhead_frame = frame
            raise

    def _action(self, name, data):
        e, p = self.editor, self.project
        ids = data.get("ids", [])
        if p and "selection" in data:
            selection = data["selection"]
            if not isinstance(selection, list) or any(not isinstance(i, str) for i in selection):
                raise ValueError("Selección inválida")
            e.select(selection, selection[0] if selection else None)
        if p and "frame" in data:
            frame = data["frame"]
            if type(frame) is not int or frame < 0:
                raise ValueError("Posición inválida")
            p.playhead_frame = min(frame, montage_end(p))
        if name in ("new", "legacy"):
            self.require_replacement(data.get("replaceToken"), data.get("discard", False))
        if name == "new":
            e.create(data.get("title") or "Mi vídeo", preferences=self.preferences)
            self.visibility = dict(voice=True, music=True, video_audio=True, subtitle=True)
        elif name == "legacy":
            from video_studio.project_files import copy_legacy
            project, root, values = copy_legacy(data["path"], e.workspace.path, self.preferences["tools"]["ffprobe"])
            e.activate(project, root, values)
            self.visibility = dict(voice=True, music=project.music_enabled, video_audio=project.video_enabled,
                                   subtitle=project.subtitles_enabled)
        elif name == "open":
            raise ValueError("Usa el selector de archivo para abrir un proyecto")
        elif name == "settings" and data.get("panel") in ("settings", "language"):
            self.settings(data["panel"], data["values"])
        elif not p:
            raise ValueError("Crea o abre un proyecto primero")
        elif name == "zoom":
            scale = data.get("scale")
            if type(scale) is not int or not 1 <= scale <= 160:
                raise ValueError("Escala inválida")
            e.state["scale"] = scale
            e.persist()
        elif name == "select":
            e.select(ids, ids[0] if ids else None)
        elif name == "seek":
            p.playhead_frame = max(0, min(int(data["frame"]), montage_end(p)))
        elif name == "block":
            scene = e.add_block()
            clip = next(c for c in editor_clips(p) if c.scene_id == scene.id and c.kind == "image")
            e.select([clip.id], clip.id)
        elif name == "move":
            draft = deepcopy(p)
            if data.get("independent"):
                self.detach(draft, ids)
            move_with_feedback(draft, ids, int(data["delta"]))
            p.__dict__.update(draft.__dict__)
            e.changed("Desplazar clips")
        elif name == "resize":
            draft = deepcopy(p)
            if data.get("independent"):
                self.detach(draft, [data["id"]])
            edit_clip(draft, data["id"], int(data["start"]), int(data["end"]), int(data["source"]))
            p.__dict__.update(draft.__dict__)
            e.changed("Recortar clip")
        elif name == "split":
            draft = deepcopy(p)
            split_clips(draft, ids, p.playhead_frame)
            p.__dict__.update(draft.__dict__)
            e.changed("Dividir clips")
        elif name == "delete":
            delete_clips(p, ids)
            e.changed("Eliminar clips")
        elif name == "history":
            e.undo(int(data["index"]))
        elif name == "link":
            a, b = self.clip(data["left"]), self.clip(data["right"])
            toggle_link(p, a.scene_id, b.scene_id)
            e.changed("Vincular bloques")
        elif name == "vertical_link":
            scene = next(s for s in p.scenes if s.id == data["scene"])
            scene.linked = not scene.linked
            if not scene.linked:
                p.block_links = [pair for pair in p.block_links if scene.id not in pair]
            from video_studio.ripple import validate_links
            validate_links(p)
            e.changed("Vincular bloque")
        elif name == "subtitle_group_place":
            draft = deepcopy(p)
            place_display_group(draft, data["id"], data["delta"])
            self.project.__dict__.update(draft.__dict__)
            entry = describe("subtitle_move", self.project, clip_ids=[data["id"]])
            e.changed(entry.text, entry.icon)
        elif name == "subtitle_place":
            draft = deepcopy(p)
            place_display_cue(draft, data["id"], data["index"], data["start"], data["end"])
            self.project.__dict__.update(draft.__dict__)
            entry = describe("subtitle_move", self.project, clip_ids=[data["id"]])
            e.changed(entry.text, entry.icon)
        elif name == "subtitle_cue":
            p = deepcopy(p)
            clip = next(c for c in editor_clips(p) if c.id == data["id"])
            if clip.kind != "subtitle":
                raise ValueError("Selecciona una frase de subtítulo")
            scene = next(s for s in p.scenes if s.id == clip.scene_id)
            cues = scene_cues(scene, p.clips or [])
            index, start, end = data["index"], data["start"], data["end"]
            if any(type(n) is not int for n in (index, start, end)) or not 0 <= index < len(cues):
                raise ValueError("Tiempo de subtítulo inválido")
            old_start = cues[index].start
            tail = data.get("tail", scene.subtitle_extensions.get(str(old_start), 0))
            if type(tail) is not int or tail < 0:
                raise ValueError("Extensión de subtítulo inválida")
            cues[index] = Cue(start, end, cues[index].text)
            validate_cues(cues, source_duration(scene, p.clips or []))
            scene.subtitle_extensions.pop(str(old_start), None)
            if str(old_start) in scene.subtitle_positions and start != old_start:
                scene.subtitle_positions[str(start)] = scene.subtitle_positions.pop(str(old_start))
            if tail: scene.subtitle_extensions[str(start)] = tail
            if str(old_start) in scene.subtitle_breaks and start != old_start:
                scene.subtitle_breaks[str(start)] = scene.subtitle_breaks.pop(str(old_start))
            scene.subtitle_cues = [asdict(cue) for cue in cues]
            validate_display(p)
            self.project.__dict__.update(p.__dict__)
            entry = describe("subtitle_timing", self.project, clip_ids=[clip.id])
            e.changed(entry.text, entry.icon)
        elif name in ("subtitle_split", "subtitle_join"):
            draft = deepcopy(p)
            if name == "subtitle_split":
                split_display_cue(draft, data["id"], data["index"], data["frame"])
                operation = "subtitle_split"
            else:
                join_display_cues(draft, data["id"], data["index"])
                operation = "subtitle_join"
            validate_display(draft)
            self.project.__dict__.update(draft.__dict__)
            entry = describe(operation, self.project, clip_ids=[data["id"]])
            e.changed(entry.text, entry.icon)
        elif name == "subtitle_link":
            toggle_subtitle_link(p, data["id"].removeprefix("subtitle:"))
            e.changed("Vincular subtítulos")
        elif name == "visibility":
            track = data["track"]
            if track not in self.visibility:
                raise ValueError("Pista desconocida")
            self.visibility[track] = not self.visibility[track]
        elif name == "enable_track":
            attr = {"music":"music_enabled", "video_audio":"video_enabled", "subtitle":"subtitles_enabled"}.get(data["track"])
            if not attr:
                raise ValueError("Pista desconocida")
            setattr(p, attr, not getattr(p, attr))
            e.changed("Activación de pista")
        elif name == "range":
            if data.get("side") == "auto":
                set_automatic(p)
            else:
                set_boundary(p, data["side"], p.playhead_frame)
            e.changed("Intervalo de vídeo")
        elif name == "dissolve":
            a, b = self.clip(data["left"]), self.clip(data["right"])
            p.dissolves[dissolve_key(a, b)] = not dissolve_enabled(p, a, b)
            e.changed("Disolución")
        elif name == "generate":
            scenes = narration.live_narration_scenes(p)
            if data.get("scene"):
                scenes = [s for s in scenes if s.id == data["scene"]]
            tools = self.preferences["tools"]
            for scene in scenes:
                language, voice, speed = narration.voice_config(scene, p.narration_defaults)
                narration.generate(scene, e.root, tools["kokoro_python"], language, voice, speed,
                                   pronunciations=p.pronunciations, ffmpeg=tools["ffmpeg"])
                if not scene.narration_target_frames:
                    from video_studio.timeline import frames, resize_automatic
                    resize_automatic(p, scene.id, frames(scene.narration["duration_seconds"]))
            e.changed("Generar narraciones")
        elif name == "settings":
            self.settings(data["panel"], data["values"])
        else:
            raise ValueError("Operación desconocida")
        return self.state()

    def settings(self, panel, v):
        p = deepcopy(self.project)
        if panel in ("settings", "language"):
            updated = deepcopy(self.preferences)
            if panel == "language":
                updated["language"] = str(v.get("uiLanguage", "ES")).lower()
            else:
                updated["theme"] = "light" if v.get("theme") == "Claro" else "dark"
                updated["language"] = str(v.get("uiLanguage", "ES")).lower()
                new = updated["new_project"]
                for key, target in (("resolution","resolution"), ("scale","scale"), ("voiceVolume","voice_volume"),
                                    ("musicVolume","music_volume"), ("videoVolume","video_volume"),
                                    ("subSize","subtitle_size"), ("subOpacity","subtitle_opacity"),
                                    ("musicEnabled","music_enabled"), ("videoEnabled","video_enabled"),
                                    ("subEnabled","subtitles_enabled"), ("startColor","start_color"), ("endColor","end_color")):
                    if key in v:
                        new[target] = float(v[key])/100 if key in ("voiceVolume","musicVolume","videoVolume","subOpacity") else v[key]
                if "subColor" in v: new["subtitle_color"] = v["subColor"].lower()
                for key, target in (("imageProfile","image_profile"), ("sessionProfile","session_profile"), ("policy","visual_policy")):
                    if key in v: updated["preparation"][target] = v[key]
                for key in ("ffmpeg", "ffprobe"):
                    if key in v: updated["tools"][key] = v[key]
                if "python" in v: updated["tools"]["kokoro_python"] = v["python"]
                for key, target in (("projectsPath", "projects"), ("exportsPath", "exports")):
                    if key in v: updated["paths"][target] = v[key]
            self.preferences = app_settings.save_settings(updated, previous=self.preferences)
            return
        if panel == "title":
            title = str(v.get("title", "")).strip()
            if not title:
                raise ValueError("Escribe un título")
            p.title = title
        elif panel in ("volumes", "voiceVolume", "musicVolume", "videoVolume"):
            for key, attr in (("musicEnabled", "music_enabled"), ("videoEnabled", "video_enabled")):
                if key in v:
                    setattr(p, attr, bool(v[key]))
            for key, attr in (("voiceVolume","voice_volume"), ("musicVolume","music_volume"), ("videoVolume","video_volume")):
                if key in v:
                    setattr(p, attr, max(0, min(100, float(v[key])))/100)
        elif panel == "subtitles":
            p.subtitle_size = max(2, min(8, float(v.get("subSize", p.subtitle_size))))
            p.subtitle_color = "black" if v.get("subColor") == "Negro" else "white"
            p.subtitle_opacity = max(0, min(100, float(v.get("subOpacity", 68))))/100
            for key, rows in v.get("cueDrafts", {}).items():
                c = self.clip(key.removeprefix("subtitle:")) if key.startswith("subtitle:") else None
                if c is None: continue
                scene = next(s for s in p.scenes if s.id == c.scene_id)
                cues = [Cue(round(float(r["start"])*30), round(float(r["end"])*30), str(r["text"])) for r in rows]
                validate_cues(cues, source_duration(scene, p.clips))
                scene.subtitle_cues = [asdict(cue) for cue in cues]
                starts = {str(cue.start) for cue in cues}
                scene.subtitle_extensions = {k:v for k,v in scene.subtitle_extensions.items() if k in starts}
                scene.subtitle_breaks = {k:v for k,v in scene.subtitle_breaks.items() if k in starts}
                scene.subtitle_positions = {k:v for k,v in scene.subtitle_positions.items() if k in starts}
        elif panel == "fades":
            from video_studio.fade_colors import valid_color
            for key, attr in (("startColor", "start_color"), ("endColor", "end_color")):
                if key in v and valid_color(v[key]): setattr(p, attr, v[key])
        elif panel == "voice":
            lang = v.get("language", "auto")
            if lang == "auto":
                p.narration_defaults = narration.make_voice_defaults("auto", None, None, narration.voice_preferences(p.narration_defaults))
            else:
                p.narration_defaults = narration.make_voice_defaults(lang, v.get("voice"), float(v.get("speed", 1)), narration.voice_preferences(p.narration_defaults))
        elif panel == "pronunciation":
            p.pronunciations = {row["term"]: row["reading"] for row in v.get("terms", [])
                                if row.get("term") and row.get("reading")}
        elif panel == "videoClip":
            key = v["clipId"]
            p.video_audio_controls[key] = {"enabled": bool(v.get("enabled", True)),
                                           "volume": max(0, min(100, float(v.get("volume", 100))))/100}
        elif panel == "clip":
            c = self.clip(v["clipId"])
            s = next(s for s in p.scenes if s.id == c.scene_id)
            script = str(v.get("script", s.script))
            if script != s.script:
                s.script = script
                s.subtitle_cues = None
                s.subtitle_extensions.clear()
                s.subtitle_breaks.clear()
                s.subtitle_positions.clear()
            if "language" in v:
                s.voice_settings = {"language":v["language"], "voice":v.get("voice"), "speed":float(v.get("speed", 1))}
        else:
            raise ValueError("Configuración aún no disponible")
        self.project.__dict__.update(p.__dict__)
        self.editor.changed("Configuración · " + panel)
