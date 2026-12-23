import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from video_studio.project import Project
from video_studio.render import edge_fades, probe, render_timeline
from video_studio.timeline import Clip
from video_studio.timeline_view import timeline_html
from test_render_integration import png


class VisualFadesTests(unittest.TestCase):
    def test_colors_persist_and_old_projects_default_to_black(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Project("Prueba", start_color="white")
            p.save(directory)
            self.assertEqual((Project.load(directory).start_color, Project.load(directory).end_color),
                             ("white", "black"))
            path = Path(directory) / "project.json"
            data = json.loads(path.read_text())
            del data["start_color"], data["end_color"]
            path.write_text(json.dumps(data))
            self.assertEqual((Project.load(directory).start_color, Project.load(directory).end_color),
                             ("black", "black"))
            data["end_color"] = "red"
            path.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                Project.load(directory)

    def test_thumbnail_keeps_handles_and_missing_file_falls_back(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Project("Prueba", clips=[])
            scene = p.add_scene()
            scene.image = "image.png"
            p.clips.append(Clip("clip", scene.id, "image", 0, 60))
            path = Path(directory) / scene.image
            png(path, (255, 0, 0))
            html = timeline_html(p, None, root=directory, image_url=lambda _: '/image?a=1&b=2')
            self.assertIn('src="/image?a=1&amp;b=2"', html)
            self.assertIn('data-edge="left"', html)
            self.assertIn('data-edge="right"', html)
            path.unlink()
            html = timeline_html(p, None, root=directory, image_url=lambda _: '/image')
            self.assertNotIn('<img class="vs-thumbnail"', html)
            self.assertIn("Bloque 1", html)
            scene.image = "../outside.png"
            self.assertNotIn('<img class="vs-thumbnail"', timeline_html(
                p, None, root=directory, image_url=lambda _: '/image'))

    def test_fade_length_and_single_frame(self):
        p = Project("Prueba", start_color="white")
        self.assertIn("fade=t=in:s=0:n=15:color=white", edge_fades(p, 90))
        self.assertIn("fade=t=out:s=74:n=15:color=black", edge_fades(p, 90))
        self.assertEqual(edge_fades(p, 1), "fade=t=in:s=0:n=1:color=white")
        self.assertIn("n=1:", edge_fades(p, 2))
        with self.assertRaises(ValueError):
            edge_fades(p, 0)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg no disponible")
    def test_render_edges_and_duration(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            p = Project("Prueba", clips=[], start_color="white", end_color="black")
            scene = p.add_scene()
            scene.script, scene.image = "Rojo", "red.png"
            png(root / scene.image, (255, 0, 0))
            p.clips.append(Clip("clip", scene.id, "image", 0, 60))
            output = render_timeline(p, root, root / "preview.mp4", preview=True)
            video = next(s for s in probe(output)["streams"] if s["codec_type"] == "video")
            self.assertAlmostEqual(float(video["duration"]), 2, delta=0.07)
            raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(output),
                                           "-vf", "crop=2:2,scale=1:1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
            pixels = [tuple(raw[i:i + 3]) for i in range(0, len(raw), 3)]
            self.assertGreater(min(pixels[0]), 220)
            self.assertGreater(pixels[30][0], 200)
            self.assertLess(max(pixels[30][1:]), 40)
            self.assertLess(max(pixels[-1]), 35)
