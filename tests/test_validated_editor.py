"""Contratos del editor principal basado en la UX validada."""
import io
import asyncio
import os
import shutil
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image
from fastapi.testclient import TestClient
from video_studio.web_editor.app import BrowserServer, create_app, main


class ValidatedEditorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {"VIDEO_STUDIO_CONFIG_DIR": self.temp.name})
        self.env.start()
        self.client = TestClient(create_app(), base_url="http://127.0.0.1")
        self.client.__enter__()
        self.headers = {"X-Video-Studio": "1"}

    def tearDown(self):
        self.client.__exit__(None, None, None)
        self.env.stop()
        self.temp.cleanup()

    def action(self, name, **data):
        return self.client.post("/api/action", json={"name": name, "data": data}, headers=self.headers)

    @unittest.skipUnless(shutil.which("ffprobe"), "FFprobe necesario para importar audio")
    def test_unlinked_subtitle_move_undo_and_reopen(self):
        import wave
        self.action("new", title="Desvincular")
        state = self.action("block").json()
        image = next(c for c in state["clips"] if c["type"] == "image")
        self.action("settings", panel="clip", values={"clipId":image["id"], "script":"Una frase completa"})
        audio = io.BytesIO()
        with wave.open(audio, "wb") as stream:
            stream.setparams((1, 2, 24000, 0, "NONE", "not compressed"))
            stream.writeframes(b"\0\0" * 120000)
        response = self.client.post("/api/upload", params={"kind":"audio", "filename":"voz.wav",
                                    "scene":image["group"]}, content=audio.getvalue(), headers=self.headers)
        self.assertEqual(response.status_code, 200, response.text)
        state = response.json()
        sub = next(c for c in state["clips"] if c["type"] == "subtitle")
        voice = next(c for c in state["clips"] if c["type"] == "voice")
        row = state["subtitleDisplay"][0]
        self.assertEqual(self.action("subtitle_place", id=sub["id"], index=0,
                                     start=180, end=180+row["end"]-row["start"]).status_code, 400)
        self.assertEqual(self.action("subtitle_link", id=sub["id"]).status_code, 200)
        response = self.action("subtitle_place", id=sub["id"], index=0,
                               start=180, end=180+row["end"]-row["start"])
        self.assertEqual(response.status_code, 200, response.text)
        moved = response.json()
        self.assertEqual(moved["subtitleDisplay"][0]["start"], 180)
        same_voice = next(c for c in moved["clips"] if c["id"] == voice["id"])
        self.assertEqual((same_voice["start"], same_voice["end"]), (voice["start"], voice["end"]))
        undone = self.action("history", index=len(moved["history"])-1).json()
        self.assertEqual(undone["subtitleDisplay"][0]["start"], row["start"])
        archive = self.client.post("/api/save", headers=self.headers)
        opened = self.client.post("/api/upload", params={"kind":"open", "filename":"prueba.zip"},
                                  content=archive.content, headers=self.headers)
        self.assertEqual(opened.status_code, 200, opened.text)
        self.assertEqual(opened.json()["subtitleDisplay"], undone["subtitleDisplay"])

    def test_subtitle_split_join_and_undo(self):
        self.action("new", title="Gestos")
        state = self.action("block").json()
        image = next(c for c in state["clips"] if c["type"] == "image")
        state = self.action("settings", panel="clip", values={
            "clipId":image["id"], "script":"Una frase completa aquí"}).json()
        sub = next(c for c in state["clips"] if c["type"] == "subtitle")
        response = self.action("subtitle_split", id=sub["id"], index=0, frame=60)
        self.assertEqual(response.status_code, 200, response.text)
        divided = response.json()
        self.assertEqual(len(divided["subtitleDisplay"]), 2)
        response = self.action("subtitle_join", id=sub["id"], index=1)
        self.assertEqual(response.status_code, 200, response.text)
        joined = response.json()
        self.assertEqual(joined["subtitleDisplay"][0]["text"], "Una frase completa aquí")
        undone = self.action("history", index=len(joined["history"])-1)
        self.assertEqual(undone.status_code, 200, undone.text)
        self.assertEqual(undone.json()["subtitleDisplay"], divided["subtitleDisplay"])

    def test_ruler_scrub_is_silent_and_local_until_release(self):
        source = Path("video_studio/web_editor/studio.js").read_text()
        scrub = source.split("function scrubRuler(", 1)[1].split("function limits(", 1)[0]
        self.assertIn("stop();", scrub)
        self.assertIn("updateClock();", scrub)
        self.assertIn("pointermove", scrub)
        self.assertIn("real('seek'", scrub)
        self.assertNotIn("syncMedia()", scrub)

    def test_subtitle_track_timing_and_persistence(self):
        self.action("new", title="Frases")
        state = self.action("block").json()
        image = next(c for c in state["clips"] if c["type"] == "image")
        response = self.action("settings", panel="clip", values={"clipId":image["id"], "script":"Uno. Dos."})
        self.assertEqual(response.status_code, 200, response.text)
        state = response.json()
        sub = next(c for c in state["clips"] if c["type"] == "subtitle")
        cues = state["subtitles"][sub["id"]]["cues"]
        self.assertEqual(len(cues), 2)
        end = round(cues[0]["end"] * 30)
        response = self.action("subtitle_cue", id=sub["id"], index=0, start=1, end=end)
        self.assertEqual(response.status_code, 200, response.text)
        state = response.json()
        self.assertAlmostEqual(state["subtitles"][sub["id"]]["cues"][0]["start"], 1/30)
        invalid = self.action("subtitle_cue", id=sub["id"], index=0, start=1, end=end+1)
        self.assertEqual(invalid.status_code, 400)
        archive = self.client.post("/api/save", headers=self.headers)
        opened = self.client.post("/api/upload", params={"kind":"open", "filename":"frases.zip"},
                                  content=archive.content, headers=self.headers)
        self.assertEqual(opened.status_code, 200, opened.text)
        self.assertEqual(opened.json()["subtitles"][sub["id"]]["cues"], state["subtitles"][sub["id"]]["cues"])

    def test_subtitle_track_geometry_and_style(self):
        import subprocess
        if shutil.which("node"):
            subprocess.run(["node", "tests/subtitle_track.js"], check=True, timeout=15)
        static = Path("video_studio/web_editor")
        self.assertIn("subtitleDisplay.filter", (static / "studio.js").read_text())
        self.assertIn("SubtitleTrack.place", (static / "studio.js").read_text())
        self.assertIn("1cqh", (static / "studio.css").read_text())
        self.assertNotIn("subBgColor", (static / "panels.js").read_text())
        self.assertIn("subtitle-list", (static / "panels.js").read_text())

    def test_primary_shell_and_local_origin(self):
        page = self.client.get("/")
        self.assertIn('id="timelineScroll"', page.text)
        self.assertIn('studio.css', page.text)
        self.assertEqual(self.client.post("/api/action", json={"name": "new"}).status_code, 403)
        self.assertEqual(self.client.post("/api/action", json={"name":"new"},
                         headers={**self.headers, "Origin":"https://example.org"}).status_code, 403)

    def test_edit_media_history_and_archive(self):
        self.assertEqual(self.action("new", title="Montaje").status_code, 200)
        state = self.action("block").json()
        image = next(c for c in state["clips"] if c["type"] == "image")
        self.assertEqual(self.action("resize", id=image["id"], start=0, end=120, source=0).status_code, 200)
        buf = io.BytesIO()
        Image.new("RGB", (320, 180), "navy").save(buf, "PNG")
        response = self.client.post("/api/upload", params={"kind":"image", "filename":"imagen.png"},
                                    content=buf.getvalue(), headers=self.headers)
        self.assertEqual(response.status_code, 200, response.text)
        state = response.json()
        asset = next(a for a in state["assets"] if a["type"] == "image")
        self.assertEqual(self.client.get(asset["src"]).status_code, 200)
        self.assertEqual(self.action("history", index=0).status_code, 200)
        self.assertEqual(self.action("history", index=len(state["history"])).status_code, 200)
        archive = self.client.post("/api/save", headers=self.headers)
        self.assertEqual(archive.status_code, 200, archive.text[:200])
        opened = self.client.post("/api/upload", params={"kind":"open","filename":"montaje.zip"},
                                  content=archive.content, headers=self.headers)
        self.assertEqual(opened.status_code, 200, opened.text)
        self.assertEqual(opened.json()["title"], "Montaje")

    def test_settings_and_invalid_operations(self):
        self.assertEqual(self.action("settings", panel="language", values={"uiLanguage":"EN"}).status_code, 200)
        self.assertEqual(self.action("new", title="Prueba").status_code, 200)
        self.assertEqual(self.action("block").status_code, 200)
        self.assertEqual(self.action("settings", panel="title", values={"title":"Otro título"}).status_code, 200)
        self.assertEqual(self.client.get("/api/state").json()["title"], "Otro título")
        before = self.client.get("/api/state").json()
        self.assertEqual(self.action("move", ids=["inexistente"], delta=1).status_code, 400)
        after = self.client.get("/api/state").json()
        self.assertEqual(before["clips"], after["clips"])

    def test_track_visibility_and_activation_are_independent(self):
        self.action("new", title="Pistas")
        before = self.action("block").json()
        hidden = self.action("visibility", track="music").json()
        self.assertFalse(hidden["visible"]["music"])
        self.assertEqual(hidden["enabled"]["music"], before["enabled"]["music"])
        disabled = self.action("enable_track", track="music").json()
        self.assertNotEqual(disabled["enabled"]["music"], before["enabled"]["music"])
        self.assertFalse(disabled["visible"]["music"])
        self.assertEqual(self.action("enable_track", track="voice").status_code, 400)

    def test_launcher_opens_local_browser_when_ready(self):
        async def started(server, sockets=None):
            server.started = True
        server = BrowserServer(None, 8765)
        with patch("uvicorn.Server.startup", started), \
             patch("video_studio.web_editor.app.webbrowser.open", return_value=True) as browser:
            asyncio.run(server.startup())
            browser.assert_called_once_with("http://127.0.0.1:8765/")
        server.started = False
        async def failed(server, sockets=None):
            server.started = False
        with patch("uvicorn.Server.startup", failed), patch("video_studio.web_editor.app.webbrowser.open") as browser:
            asyncio.run(server.startup())
            browser.assert_not_called()
        with patch.dict(os.environ, {"VIDEO_STUDIO_PORT":"8765", "VIDEO_STUDIO_NO_BROWSER":"1"}), \
             patch("video_studio.web_editor.app.create_app") as factory, \
             patch("video_studio.web_editor.app.BrowserServer") as server_factory, \
             patch("video_studio.platform_tools.refresh_tool_path"):
            main()
            factory.assert_called_once_with()
            config, browser_port = server_factory.call_args.args
            self.assertEqual((config.host, config.port, browser_port), ("127.0.0.1", 8765, None))
            server_factory.return_value.run.assert_called_once()

    def test_invalid_resize_and_image_leave_project_unchanged(self):
        self.action("new", title="Pistas")
        before = self.action("block").json()
        clip = next(c for c in before["clips"] if c["type"] == "image")
        response = self.action("resize", id=clip["id"], start=0, end=-1, source=0, independent=True,
                               frame=10, selection=[])
        self.assertEqual(response.status_code, 400)
        response = self.client.post("/api/upload", params={"kind":"image", "filename":"bad.png", "scene":clip["group"]},
                                    content=b"invalid", headers=self.headers)
        self.assertEqual(response.status_code, 400)
        after = self.client.get("/api/state").json()
        self.assertEqual(before["clips"], after["clips"])
        self.assertEqual(before["history"], after["history"])
        self.assertEqual(before["head"], after["head"])
        self.assertEqual(before["selected"], after["selected"])

    def test_dissolve_between_visuals(self):
        self.action("new", title="Transición")
        self.action("block")
        state = self.action("block").json()
        visuals = [c for c in state["clips"] if c["type"] == "image"]
        left, right = sorted(visuals, key=lambda c: c["start"])
        response = self.action("dissolve", left=left["id"], right=right["id"])
        self.assertEqual(response.status_code, 200, response.text)
        self.assertFalse(response.json()["dissolves"][left["id"] + ":" + right["id"]])

    def test_preview_preparation_is_scoped_to_session(self):
        self.action("new", title="Vista previa")
        state = self.action("block").json()
        voice = next(c for c in state["clips"] if c["type"] == "voice")
        target = Path(self.temp.name) / "preview.m4a"
        target.write_bytes(b"audio")
        with patch("video_studio.live_preview.prepare_media", return_value=target):
            response = self.client.post("/api/preview", json={"token":state["token"], "revision":state["revision"],
                                        "id":voice["id"]}, headers=self.headers)
        self.assertEqual(response.status_code, 200, response.text)
        url = response.json()["url"]
        self.assertEqual(self.client.get(url).content, b"audio")
        self.action("settings", panel="title", values={"title":"Revisión nueva"})
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.post("/api/preview", json={"token":state["token"], "revision":state["revision"],
                         "id":voice["id"]}, headers=self.headers).status_code, 400)
        self.action("new", title="Otro", replaceToken=state["token"], discard=True)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.post("/api/preview", json={"token":state["token"], "revision":state["revision"], "id":voice["id"]},
                                          headers=self.headers).status_code, 400)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "Requiere FFmpeg y FFprobe")
    def test_export_and_missing_project(self):
        response = self.client.post("/api/export", json={"resolution":"360p"}, headers=self.headers)
        self.assertEqual(response.status_code, 400)
        self.action("settings", panel="settings", values={"exportsPath":self.temp.name,
                    "ffmpeg":shutil.which("ffmpeg"), "ffprobe":shutil.which("ffprobe")})
        self.action("new", title="Exportación")
        image = io.BytesIO()
        Image.new("RGB", (32, 18), "navy").save(image, "PNG")
        response = self.client.post("/api/upload", params={"kind":"image", "filename":"imagen.png"},
                                    content=image.getvalue(), headers=self.headers)
        self.assertEqual(response.status_code, 200, response.text)
        response = self.client.post("/api/export", json={"resolution":"360p"}, headers=self.headers)
        self.assertEqual(response.status_code, 200, response.text)
        self.assertTrue(Path(response.json()["path"]).is_file())

    def test_replacement_requires_decision_and_preserves_failed_open(self):
        state = self.action("new", title="Original").json()
        token = state["token"]
        self.assertEqual(self.action("new", title="Nuevo").status_code, 400)
        self.assertEqual(self.action("new", title="Nuevo", replaceToken="old", discard=True).status_code, 400)
        failed = self.client.post("/api/upload", params={"kind":"open", "filename":"bad.zip",
            "replaceToken":token, "discard":"true"}, content=b"invalid", headers=self.headers)
        self.assertEqual(failed.status_code, 400)
        self.assertEqual(self.client.get("/api/state").json()["token"], token)
        result = self.action("new", title="Nuevo", replaceToken=token, discard=True)
        self.assertEqual(result.status_code, 200, result.text)
        self.assertNotEqual(result.json()["token"], token)

    def test_save_allows_replacement_without_discard(self):
        state = self.action("new", title="Original").json()
        saved = self.client.post("/api/save", headers=self.headers)
        self.assertEqual(saved.status_code, 200)
        result = self.action("new", title="Nuevo", replaceToken=state["token"])
        self.assertEqual(result.status_code, 200, result.text)

    def test_export_progress_is_available(self):
        self.assertEqual(self.client.get("/api/progress/unknown").json(), {})
        self.action("settings", panel="settings", values={"exportsPath":self.temp.name})
        self.action("new", title="Progreso")
        def render(*args, **kwargs):
            kwargs["progress"](.5, "Codificando")
            report = self.client.get("/api/progress/test-job").json()
            self.assertEqual(report["fraction"], .5)
            self.assertEqual(report["message"], "Codificando")
        with patch("video_studio.web_editor.app.render_timeline", side_effect=render):
            result = self.client.post("/api/export", json={"job":"test-job"}, headers=self.headers)
        self.assertEqual(result.status_code, 200)

    def test_direct_project_picker(self):
        import subprocess
        if not shutil.which("node"):
            self.skipTest("Node no disponible")
        subprocess.run(["node", "tests/direct_project_open.js"], check=True, timeout=15)

    def test_timeline_scale_and_saved_view(self):
        import subprocess
        if shutil.which("node"):
            subprocess.run(["node", "tests/timeline_scale.js"], check=True, timeout=15)
        state = self.action("new", title="Escala").json()
        self.assertEqual(self.action("zoom", scale=0).status_code, 400)
        result = self.action("zoom", scale=1)
        self.assertEqual(result.status_code, 200, result.text)
        self.assertEqual(result.json()["scale"], 1)
        archive = self.client.post("/api/save", headers=self.headers)
        self.assertEqual(archive.status_code, 200)
        opened = self.client.post("/api/upload", params={"kind":"open","filename":"scale.zip"},
                                  content=archive.content, headers=self.headers)
        self.assertEqual(opened.status_code, 200, opened.text)
        self.assertEqual(opened.json()["scale"], 1)

    def test_audio_track_controls_and_volume_inclusion(self):
        import subprocess
        if shutil.which("node"):
            subprocess.run(["node", "tests/track_controls.js"], check=True, timeout=15)
        self.action("new", title="Audio")
        result = self.action("settings", panel="videoVolume", values={"videoEnabled":False,"videoVolume":35})
        self.assertEqual(result.status_code, 200, result.text)
        self.assertFalse(result.json()["enabled"]["video_audio"])
        self.assertEqual(result.json()["config"]["volumes"]["videoVolume"], 35)
        result = self.action("settings", panel="musicVolume", values={"musicEnabled":False,"musicVolume":45})
        self.assertFalse(result.json()["enabled"]["music"])
        result = self.action("settings", panel="musicVolume", values={"musicEnabled":True})
        self.assertTrue(result.json()["enabled"]["music"])
