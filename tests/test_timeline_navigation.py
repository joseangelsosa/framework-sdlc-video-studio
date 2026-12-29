"""Navegación y avisos durante la edición del montaje."""
from pathlib import Path
import shutil
import subprocess
import unittest

from video_studio.project import Project
from video_studio.project_files import editor_state
from video_studio.ripple import move_with_feedback
from video_studio.timeline import append_scene
from video_studio.timeline_view import STYLE_AND_SCRIPT


class NavigationTests(unittest.TestCase):
    def test_minimum_zoom_is_saved(self):
        project = Project("Escala", clips=[])
        self.assertEqual(editor_state(project, scale=1)["scale"], 1)
        for invalid in (0, -1, 161, True):
            with self.assertRaises(ValueError):
                editor_state(project, scale=invalid)

    def test_link_blocks_move_and_explains_how_to_release(self):
        project = Project("Enlaces", clips=[])
        for _ in range(3):
            append_scene(project, project.add_scene(), 30)
        clip = next(c for c in project.clips if c.kind == "image" and c.start == 30)
        before = [(c.id, c.start, c.end) for c in project.clips]
        with self.assertRaisesRegex(ValueError, "Desactiva la cadena"):
            move_with_feedback(project, [clip.id], -30)
        self.assertEqual(before, [(c.id, c.start, c.end) for c in project.clips])
        project.block_links.clear()
        move_with_feedback(project, [clip.id], -30)
        self.assertEqual(clip.start, 0)

    def test_startup_shows_inactive_sections_until_project(self):
        source = (Path(__file__).resolve().parents[1] / "video_studio/ui.py").read_text()
        self.assertIn('("vs-section vs-project-panel vs-active-panel" + ("" if project else " vs-inactive"))', source)
        self.assertIn('("vs-section vs-player-panel" + ("" if project else " vs-inactive"))', source)
        self.assertIn('inactive = "" if project else " vs-inactive"', source)
        self.assertIn('classes("vs-timeline-area" + inactive)', source)
        self.assertIn("'inert aria-disabled=", source)
        self.assertIn('timeline_html(Project("", clips=[]), None, controls=False)', source)
        self.assertIn('.vs-inactive {opacity:.6; pointer-events:none}', STYLE_AND_SCRIPT)

    @unittest.skipUnless(shutil.which("node"), "Node no disponible para probar el arrastre")
    def test_scroll_towards_both_edges_and_stop(self):
        start = STYLE_AND_SCRIPT.index(" function scrollDuringDrag(time)")
        end = STYLE_AND_SCRIPT.index(" document.addEventListener('pointermove'", start)
        function = STYLE_AND_SCRIPT[start:end]
        harness = """
const window={innerWidth:800};
let scrollFrame=0,lastPointer={clientX:130},lastScrollTime=0,updates=0;
const scroller={scrollLeft:100,getBoundingClientRect:()=>({left:0,right:800})};
let gesture={mode:'move',moved:true,canvas:{closest:()=>scroller}};
function requestAnimationFrame(){return 1}
function updatePointer(){updates++}
""" + function + """
scrollDuringDrag(16);
if (!(scroller.scrollLeft < 100 && updates === 1)) throw Error('izquierda');
lastPointer.clientX=795;
const previous=scroller.scrollLeft;
scrollDuringDrag(32);
if (!(scroller.scrollLeft > previous && updates === 2)) throw Error('derecha');
lastPointer.clientX=400;
const middle=scroller.scrollLeft;
scrollDuringDrag(48);
if (scroller.scrollLeft !== middle) throw Error('centro');
gesture=null; scrollDuringDrag(64);
if (scrollFrame !== 0) throw Error('fin');
"""
        subprocess.run(["node", "-e", harness], check=True, capture_output=True, text=True)
