from dataclasses import asdict
import json
from pathlib import Path
import stat
import tempfile
import unittest
from zipfile import ZipFile, ZipInfo

from video_studio.narration import narration_status
from video_studio.project import Project, Scene
from video_studio.project_files import (SessionWorkspace, copy_legacy, default_project_directory, editor_state, project_filename,
                                        read_archive, snapshot, write_archive)
from video_studio.timeline import Clip


class ProjectFilesTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.destination = Path(self.temporary.name).resolve()
        self.session = SessionWorkspace()
        self.addCleanup(self.session.close)
        self.root = self.session.path / "first"
        (self.root / "assets/music").mkdir(parents=True)
        self.assets = {"assets/image.png": b"image", "assets/voice.wav": b"voice",
                       "assets/music/track.mp3": b"music"}
        for name, value in self.assets.items():
            (self.root / name).write_bytes(value)
        (self.root / "assets/unused.png").write_bytes(b"orphan")
        self.scene = Scene(id="A", script="Guion", image="assets/image.png", audio="assets/voice.wav",
                           narration={"duration_seconds": 4, "voice": "ef_dora"},
                           pending_image="imagen.png", image_prompt="Descripción", linked=False,
                           voice_settings={"language": "es", "voice": "ef_dora", "speed": 1.1},
                           subtitle_cues=[{"start": 0, "end": 20, "text": "Guion"}])
        self.project = Project("Mi vídeo", scenes=[self.scene], clips=[
            Clip("image", "A", "image", 7, 100, 2, False),
            Clip("voice", "A", "audio", 10, 95, 4, False),
            Clip("music", "", "music", 0, 100, 3, False)],
            narration_defaults={"language": "es", "voice": "em_alex", "speed": 1.0},
            music={"file": "assets/music/track.mp3", "title": "Pista", "source": "local"},
            voice_volume=.7, music_volume=.15, music_enabled=False, playhead_frame=22, video_start=4, video_end=99,
            video_auto=False, start_color="white", end_color="black", subtitles_enabled=True,
            subtitle_size=6, subtitle_color="black", subtitle_opacity=.5, pronunciations={"API": "api"})
        self.view = editor_state(self.project, "A", ["image", "voice"], 140, "480p")
        self.target = self.destination / project_filename(self.project.title)

    def test_roundtrip_after_cleanup(self):
        expected = asdict(self.project)
        self.project.save(self.root, self.view)
        self.assertEqual(json.loads((self.root / "project.json").read_text())["editor"], self.view)
        saved = write_archive(self.project, self.root, self.view, self.target)
        self.assertEqual(saved, self.target)
        self.assertEqual(list(self.destination.iterdir()), [self.target])
        with ZipFile(saved) as archive:
            self.assertEqual(set(archive.namelist()), {"project.json", *self.assets})
        self.session.release(self.root)
        self.assertFalse(self.root.exists())
        reopened, new_root, view = read_archive(saved, self.session.path)
        self.assertEqual(asdict(reopened), expected)
        self.assertEqual(view, self.view)
        self.assertEqual({name: (new_root / name).read_bytes() for name in self.assets}, self.assets)
        self.assertEqual(Project.load(new_root), reopened)
        self.session.close()
        self.assertFalse(new_root.exists())
        self.assertTrue(saved.exists())

    def test_failure_retains_previous_file_and_work(self):
        write_archive(self.project, self.root, self.view, self.target)
        previous = self.target.read_bytes()
        with self.assertRaises(FileExistsError):
            write_archive(self.project, self.root, self.view, self.target)
        (self.root / self.scene.image).unlink()
        with self.assertRaisesRegex(ValueError, "Falta el recurso"):
            write_archive(self.project, self.root, self.view, self.target, overwrite=True)
        self.assertEqual(self.target.read_bytes(), previous)
        self.assertTrue(self.root.exists())
        self.assertEqual(list(self.destination.iterdir()), [self.target])
        with self.assertRaises(ValueError):
            write_archive(self.project, self.root, self.view, self.root / "wrong.zip")

    def test_invalid_archive_cannot_extract_or_replace(self):
        for invalid in ("../outside", "/absolute", "assets/../outside", "C:\\bad", "assets/unexpected"):
            with self.subTest(invalid=invalid):
                with ZipFile(self.target, "w") as archive:
                    archive.writestr("project.json", json.dumps(snapshot(self.project, self.view)))
                    for name, value in self.assets.items():
                        archive.writestr(name, value)
                    archive.writestr(invalid, b"bad")
                with self.assertRaises(ValueError):
                    read_archive(self.target, self.session.path)
                self.assertEqual(list(self.session.path.iterdir()), [self.root])
        with ZipFile(self.target, "w") as archive:
            archive.writestr("project.json", json.dumps(snapshot(self.project, self.view)))
            for name, value in self.assets.items():
                if name == self.scene.image:
                    link = ZipInfo(name)
                    link.create_system = 3
                    link.external_attr = (stat.S_IFLNK | 0o777) << 16
                    archive.writestr(link, b"/etc/passwd")
                else:
                    archive.writestr(name, value)
        with self.assertRaises(ValueError):
            read_archive(self.target, self.session.path)
        with ZipFile(self.target, "w") as archive:
            archive.writestr("project.json", json.dumps(snapshot(self.project, self.view)))
        with self.assertRaisesRegex(ValueError, "ausentes"):
            read_archive(self.target, self.session.path)
        self.assertEqual(list(self.session.path.iterdir()), [self.root])
        with ZipFile(self.target, "w") as archive:
            archive.writestr("project.json", "{}")
        with self.assertRaises(ValueError):
            read_archive(self.target, self.session.path)
        self.assertTrue(self.root.exists())

    def test_legacy_copy_and_cleanup_leave_originals_and_exports(self):
        original = self.destination / "legacy"
        original.mkdir()
        (original / "image.png").write_bytes(b"image")
        (original / "voice.wav").write_bytes(b"voice")
        project = Project("Antiguo", scenes=[Scene(id="A", script="Uno", image="image.png", audio="voice.wav"),
                                              Scene(id="B", script="Dos", image="image.png", audio="voice.wav")], version=1)
        project.save(original)
        before = (original / "project.json").read_bytes()
        imported, root, view = copy_legacy(original / "project.json", self.session.path)
        self.assertEqual(imported.version, 2)
        images = [clip for clip in imported.clips if clip.kind == "image"]
        self.assertEqual(len(images), 2)
        self.assertEqual(images[0].end, images[1].start)
        self.assertEqual(view["selected"], "A")
        self.assertEqual((root / "image.png").read_bytes(), b"image")
        video = self.destination / "export.mp4"
        video.write_bytes(b"video")
        self.session.release(root)
        self.session.close()
        self.assertEqual((original / "project.json").read_bytes(), before)
        self.assertTrue((original / "image.png").is_file())
        self.assertTrue(video.is_file())
        self.assertFalse(root.exists())

    def test_file_name_and_selection(self):
        self.assertEqual(default_project_directory(), Path.home() / "Documents" / "Video Studio")
        self.assertEqual(project_filename(" Mi/vídeo: "), "Mi_vídeo_.zip")
        self.assertEqual(editor_state(self.project, "unknown", ["voice", "gone", "voice"], 15),
                         {"selected": None, "selected_ids": ["voice"], "scale": 15, "resolution": "720p"})
        with self.assertRaises(ValueError):
            editor_state(self.project, scale=1000)

    def test_pending_resources_and_duplicate_references(self):
        self.scene.narration.update(language="es", speed=1.1)
        other = self.project.add_scene()
        other.script = "Texto pendiente"
        other.image = self.scene.image
        write_archive(self.project, self.root, self.view, self.target)
        with ZipFile(self.target) as archive:
            self.assertEqual(archive.namelist().count(self.scene.image), 1)
        reopened, _, _ = read_archive(self.target, self.session.path)
        self.assertEqual(reopened.scenes[-1].audio, "")
        self.assertEqual(narration_status(reopened.scenes[0], reopened.narration_defaults), "Lista")
        self.assertEqual(narration_status(reopened.scenes[-1], reopened.narration_defaults), "Pendiente")

    def test_block_mappings_survive_and_shared_resources_are_stored_once(self):
        self.scene.linked = True
        second = Scene(id="B", script="Segundo", image=self.scene.image, audio=self.scene.audio)
        self.project.scenes.append(second)
        self.project.clips.extend([Clip("image2", "B", "image", 100, 140),
                                   Clip("voice2", "B", "audio", 100, 140)])
        self.project.block_links = [["A", "B"]]
        write_archive(self.project, self.root, self.view, self.target)
        restored, _, _ = read_archive(self.target, self.session.path)
        self.assertEqual(restored.block_links, [["A", "B"]])
        self.assertEqual(asdict(restored), asdict(self.project))
        with ZipFile(self.target) as archive:
            self.assertEqual(archive.namelist().count(self.scene.audio), 1)

    def test_changing_project_releases_only_previous_root(self):
        self.project.save(self.root)
        newer = self.session.path / "second"
        newer.mkdir()
        self.session.release(self.root)
        self.assertFalse(self.root.exists())
        self.assertTrue(newer.exists())
        with self.assertRaises(ValueError):
            self.session.release(self.destination)
        self.assertTrue(self.destination.exists())


class ProjectFileEditorTests(unittest.TestCase):
    def test_direct_controls_and_dirty_confirmation(self):
        source = (Path(__file__).resolve().parents[1] / "video_studio/ui.py").read_text()
        self.assertIn('FILE_OPERATIONS["open_project"].icon', source)
        self.assertIn('FILE_OPERATIONS["save_project"].icon', source)
        self.assertNotIn('ui.label("Proyecto y ajustes")', source)
        self.assertNotIn('ui.button("Crear proyecto"', source)
        self.assertIn('if not is_dirty():', source)
        self.assertIn('ui.button("Continuar sin guardar"', source)
        self.assertIn("beforeunload", source)
        self.assertIn('client.on_delete(close_session)', source)
        self.assertIn('workspace.release, previous_root', source)
        self.assertIn('reserve_export(Path.cwd() / "workspace" / "exports"', source)
        self.assertIn('state["project"].save(state["root"], current_editor())', source)
        self.assertIn('if new:\n            schedule_narration(project)', source)
        self.assertIn('await background.io_bound(read_archive, temporary, workspace.path)', source)
        self.assertIn('ui.button("Exportar", icon="file_download", on_click=export_dialog)', source)
