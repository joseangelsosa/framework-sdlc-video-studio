"""Comportamiento de los enlaces y del empuje entre bloques."""
from tempfile import TemporaryDirectory
import unittest

from video_studio.project import Project
from video_studio.ripple import toggle_link, validate_links
from video_studio.timeline import append_scene, edit_clip, move_clips, validate_clips
from video_studio.timeline_view import timeline_html


def make_project():
    project = Project("Empuje", clips=[])
    for _ in range(3):
        append_scene(project, project.add_scene(), 30)
    return project


def intervals(project, kind="image"):
    return [(c.start, c.end) for c in project.clips if c.kind == kind]


class RippleTests(unittest.TestCase):
    def test_push_right_through_multiple_blocks(self):
        project = make_project()
        project.block_links.clear()
        move_clips(project, [project.clips[0].id], 10)
        expected = [(10, 40), (40, 70), (70, 100)]
        self.assertEqual(intervals(project), expected)
        self.assertEqual(intervals(project, "audio"), expected)
        validate_clips(project)

    def test_move_left_reorders_and_pushes_right(self):
        project = make_project()
        project.block_links.clear()
        for clip in project.clips:
            clip.start += 20
            clip.end += 20
        move_clips(project, [project.clips[4].id], -50)
        expected = [(50, 80), (80, 110), (20, 50)]
        self.assertEqual(intervals(project), expected)
        self.assertEqual(intervals(project, "audio"), expected)
        validate_clips(project)

    def test_linked_resize_keeps_neighbor_in_contact(self):
        project = make_project()
        first = project.clips[0]
        edit_clip(project, first.id, 0, 40, 0)
        self.assertEqual(intervals(project), [(0, 40), (40, 70), (70, 100)])
        self.assertEqual(intervals(project, "audio"), intervals(project))
        edit_clip(project, first.id, 0, 35, 0)
        self.assertEqual(intervals(project), [(0, 35), (35, 65), (65, 95)])
        validate_links(project)

    def test_left_resize_keeps_previous_block_attached(self):
        project = make_project()
        for clip in project.clips:
            clip.start += 20
            clip.end += 20
        edit_clip(project, project.clips[2].id, 40, 80, 0)
        self.assertEqual(intervals(project), [(10, 40), (40, 80), (80, 110)])
        self.assertEqual(intervals(project, "audio"), intervals(project))
        validate_links(project)

    def test_boundary_controls_reflect_link_state(self):
        project = make_project()
        a, b, _ = [s.id for s in project.scenes]
        self.assertIn('title="Romper enlace entre bloques"', timeline_html(project, None))
        toggle_link(project, a, b)
        html = timeline_html(project, None)
        self.assertIn(f'data-left="{a}" data-right="{b}"', html)
        self.assertIn('title="Unir con el bloque anterior"', html)

    def test_unlink_move_and_reconnect(self):
        project = make_project()
        a, b, c = [s.id for s in project.scenes]
        toggle_link(project, a, b)
        move_clips(project, [project.clips[2].id], 10)
        self.assertEqual(intervals(project), [(0, 30), (40, 70), (70, 100)])
        self.assertEqual(project.block_links, [[b, c]])
        toggle_link(project, a, b)
        self.assertEqual(intervals(project), [(0, 30), (30, 60), (60, 90)])
        self.assertEqual(project.block_links, [[b, c], [a, b]])
        validate_links(project)

    def test_links_and_times_survive_save(self):
        project = make_project()
        a, b, _ = [s.id for s in project.scenes]
        toggle_link(project, a, b)
        move_clips(project, [project.clips[2].id], 7)
        with TemporaryDirectory() as root:
            project.save(root)
            restored = Project.load(root)
        self.assertEqual(restored.block_links, project.block_links)
        self.assertEqual(intervals(restored), intervals(project))
        self.assertEqual(intervals(restored, "audio"), intervals(project, "audio"))
        validate_links(restored)

    def test_unlinked_image_and_voice_move_independently(self):
        project = make_project()
        project.scenes[0].linked = False
        project.block_links = [pair for pair in project.block_links if project.scenes[0].id not in pair]
        move_clips(project, [project.clips[0].id], 5)
        self.assertEqual(project.clips[0].start, 5)
        self.assertEqual(project.clips[1].start, 0)
        self.assertEqual(project.clips[2].start, 35)
        self.assertEqual(project.clips[3].start, 35)
        validate_clips(project)
        validate_links(project)


if __name__ == "__main__":
    unittest.main()
