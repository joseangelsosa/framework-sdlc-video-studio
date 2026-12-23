import json
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import unittest

from video_studio.project import Project, Scene
from video_studio.timeline import Clip, edit_clip, editor_clips, move_clips
from video_studio.ripple import toggle_subtitle_link
from video_studio.timeline_view import STYLE_AND_SCRIPT, timeline_html


ROOT = Path(__file__).resolve().parents[1]
JS = ROOT / "video_studio/timeline_ripple.js"


class LayoutParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.layout = None

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if values.get("class") == "vs-canvas":
            self.layout = json.loads(values["data-layout"])


def browser_plan(project, mode, ids, target, requested, scale=70):
    parser = LayoutParser()
    parser.feed(timeline_html(project, None, scale))
    payload = json.dumps([parser.layout, mode, ids, target, requested, scale])
    code = """
      const fs=require('fs'); global.window={};
      eval(fs.readFileSync(process.argv[1],'utf8'));
      const data=JSON.parse(fs.readFileSync(0,'utf8'));
      process.stdout.write(JSON.stringify(window.videoStudioRipple.magneticPlan(...data)));
    """
    result = subprocess.run(["node", "-e", code, str(JS)], input=payload, text=True,
                            capture_output=True, check=True, timeout=10)
    return json.loads(result.stdout)


def geometry(clips):
    return {c.id: (c.start, c.end, c.offset) for c in clips}


def compare_server(project, plan, mode, ids, target):
    delta = plan["delta"]
    if mode == "move":
        move_clips(project, ids, delta)
    elif delta:
        clip = next(c for c in editor_clips(project) if c.id == target)
        edit_clip(project, target, clip.start + (delta if mode == "left" else 0),
                  clip.end + (delta if mode == "right" else 0),
                  max(0, clip.offset + (delta if mode == "left" and clip.kind in ("audio", "subtitle", "music") else 0)))
    return geometry(editor_clips(project)), {c["id"]: (c["start"], c["end"], c["offset"]) for c in plan["clips"]}


def visual_project():
    return Project("Fronteras", scenes=[Scene(id="A", visual_only=True), Scene(id="B", visual_only=True)],
                   clips=[Clip("a", "A", "image", 0, 30), Clip("b", "B", "image", 45, 70)])


class MagneticSnapTests(unittest.TestCase):
    def test_right_and_left_resize_align_to_adjacent_clip(self):
        project = visual_project()
        plan = browser_plan(project, "right", ["a"], "a", 13)
        self.assertEqual((plan["delta"], plan["snap"]), (15, 45))
        self.assertEqual(*compare_server(project, plan, "right", ["a"], "a"))
        self.assertEqual(project.clips[0].end, project.clips[1].start)
        project = visual_project()
        plan = browser_plan(project, "left", ["b"], "b", -13)
        self.assertEqual((plan["delta"], plan["snap"]), (-15, 30))
        self.assertEqual(*compare_server(project, plan, "left", ["b"], "b"))
        self.assertEqual(project.clips[0].end, project.clips[1].start)

    def test_moving_multiple_clips_toward_voice_boundary(self):
        project = Project("Selección", scenes=[Scene(id="A", visual_only=True), Scene(id="B", visual_only=True),
                                                 Scene(id="C", audio="voice.wav", script="Texto")], clips=[
            Clip("a", "A", "image", 0, 30), Clip("b", "B", "image", 35, 55),
            Clip("voice", "C", "audio", 90, 120)])
        plan = browser_plan(project, "move", ["a", "b"], "a", 32)
        self.assertEqual((plan["delta"], plan["snap"]), (35, 90))
        self.assertEqual(*compare_server(project, plan, "move", ["a", "b"], "a"))
        self.assertEqual(project.clips[1].start - project.clips[0].end, 5)
        self.assertEqual(project.clips[1].end, project.clips[2].start)

    def test_detached_subtitle_resize_keeps_source_with_cross_track_snap(self):
        project = Project("Recorte", scenes=[Scene(id="A", audio="voice.wav", script="Texto"),
                                                Scene(id="B", visual_only=True)], clips=[
            Clip("voice", "A", "audio", 20, 70, 5), Clip("image", "B", "image", 100, 130)])
        toggle_subtitle_link(project, "voice")
        move_clips(project, ["subtitle:voice"], 10)
        plan = browser_plan(project, "right", ["subtitle:voice"], "subtitle:voice", 18)
        self.assertEqual((plan["delta"], plan["snap"]), (20, 100))
        self.assertEqual(*compare_server(project, plan, "right", ["subtitle:voice"], "subtitle:voice"))
        self.assertEqual(geometry(editor_clips(project))["subtitle:voice"], (30, 100, 5))
        self.assertEqual(geometry(editor_clips(project))["voice"], (20, 90, 5))

    def test_no_snap_to_pushed_neighbor_or_when_far(self):
        project = visual_project()
        plan = browser_plan(project, "right", ["a"], "a", 20)
        self.assertIsNone(plan["snap"])
        self.assertEqual(plan["delta"], 20)
        self.assertEqual(*compare_server(project, plan, "right", ["a"], "a"))
        project = visual_project()
        plan = browser_plan(project, "right", ["a"], "a", 9)
        self.assertIsNone(plan["snap"])
        self.assertEqual(plan["delta"], 9)
        plan = browser_plan(project, "move", ["a"], "a", -20)
        self.assertIsNone(plan["snap"])
        self.assertEqual(plan["delta"], 0)

    def test_zoom_tolerance_and_invisible_voice_placeholder(self):
        project = visual_project()
        self.assertEqual(browser_plan(project, "right", ["a"], "a", 13, scale=70)["snap"], 45)
        self.assertIsNone(browser_plan(project, "right", ["a"], "a", 13, scale=160)["snap"])
        project.scenes.append(Scene(id="C", script="Pendiente"))
        project.clips.append(Clip("pending", "C", "audio", 36, 90))
        plan = browser_plan(project, "right", ["a"], "a", 4)
        self.assertIsNone(plan["snap"])

    def test_guide_wires_pointer_and_cancellation(self):
        self.assertIn("window.videoStudioRipple.magneticPlan", STYLE_AND_SCRIPT)
        self.assertIn("guide.style.display=plan.snap===null", STYLE_AND_SCRIPT)
        self.assertIn("g.canvas.querySelector('.vs-snap-guide').style.display = 'none'", STYLE_AND_SCRIPT)
        self.assertIn("pointercancel", STYLE_AND_SCRIPT)
        # Verifica también la sintaxis de todos los scripts de la interfaz, además del solver ejecutado arriba.
        import re
        scripts = re.findall(r"<script>(.*?)</script>", STYLE_AND_SCRIPT, re.S)
        code = "const fs=require('fs'); for(const script of JSON.parse(fs.readFileSync(0,'utf8'))) new Function(script);"
        subprocess.run(["node", "-e", code], input=json.dumps(scripts), text=True, check=True, timeout=10)
