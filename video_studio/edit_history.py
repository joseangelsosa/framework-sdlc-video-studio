"""Historial de estados del proyecto durante una sesión de edición."""
from copy import deepcopy
from dataclasses import dataclass


@dataclass
class Action:
    label: str
    before: object
    after: object
    icon: str


def snapshot(project):
    result = deepcopy(project)
    result.playhead_frame = 0
    return result


class EditHistory:
    def __init__(self, limit=10):
        self.limit = limit
        self.actions = []
        self.cursor = 0
        self.baseline = None

    def reset(self, project):
        self.actions = []
        self.cursor = 0
        self.baseline = snapshot(project)

    def record(self, project, label, icon="edit"):
        after = snapshot(project)
        if self.baseline is None:
            self.baseline = after
            return False
        if after == self.baseline:
            return False
        self.actions[self.cursor:] = []
        self.actions.append(Action(label, self.baseline, after, icon))
        if len(self.actions) > self.limit:
            del self.actions[0]
        self.cursor = len(self.actions)
        self.baseline = after
        return True

    def restore(self, project, index):
        if not 0 <= index <= len(self.actions):
            return False
        if index == self.cursor:
            return False
        state = self.actions[index - 1].after if index else self.actions[0].before
        frame = project.playhead_frame
        project.__dict__.update(deepcopy(state.__dict__))
        project.playhead_frame = frame
        self.cursor = index
        self.baseline = snapshot(project)
        return True

    def undo(self, project):
        return self.restore(project, self.cursor - 1)

    def redo(self, project):
        return self.restore(project, self.cursor + 1)
