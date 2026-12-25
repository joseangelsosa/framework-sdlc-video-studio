import unittest

from video_studio.editor_session import current_hash, fingerprint, is_dirty, new_session
from video_studio.project import Project, Scene


class EditorSessionTests(unittest.TestCase):
    def test_initial_session_is_independent_and_clean(self):
        first = new_session()
        second = new_session()
        first['selected_ids'].append('other')
        self.assertEqual(second['selected_ids'], [])
        self.assertEqual((second['scale'], second['resolution']), (70, '720p'))
        self.assertIsNone(current_hash(second))
        self.assertFalse(is_dirty(second))

    def test_preview_fingerprint_ignores_playhead_but_not_project_edits(self):
        project = Project('Proyecto')
        initial = fingerprint(project)
        project.playhead_frame = 12
        self.assertEqual(fingerprint(project), initial)
        project.title = 'Otro'
        self.assertNotEqual(fingerprint(project), initial)

    def test_saved_state_tracks_selection_and_restoration(self):
        state = new_session()
        state['project'] = Project('Proyecto', scenes=[Scene(id='one'), Scene(id='two')])
        state['selected'] = 'one'
        state['saved_hash'] = current_hash(state)
        self.assertFalse(is_dirty(state))
        state['selected'] = 'two'
        self.assertTrue(is_dirty(state))
        state['selected'] = 'one'
        self.assertFalse(is_dirty(state))
        state['project'].title = 'Modificado'
        self.assertTrue(is_dirty(state))


if __name__ == '__main__':
    unittest.main()
