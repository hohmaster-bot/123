"""Ctrl+Z / Ctrl+Y in a window of the program (package 84 L3): the main window and Lite, only while that window is the
active one; a text field keeps its own (Qt gives the field the key first). Package 92: a held key sends presses faster than
the window is drawn. The first press works at once; the presses that waited while it was drawn are made together."""
import time

from PySide6.QtCore import QObject, Qt, QTimer
from PySide6.QtGui import QKeySequence, QShortcut

KEYS = (("undo", "Ctrl+Z"), ("redo", "Ctrl+Y"), ("redo", "Ctrl+Shift+Z"))
WAITED_MS = 15                         # a press that comes this soon after a drawn step waited for it


class Presses(QObject):
    def __init__(self, widget, session):
        super().__init__(widget)
        self.session, self.name, self.count, self.done_at = session, "", 0, 0.0
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.setInterval(WAITED_MS)
        self.timer.timeout.connect(self.make)

    def press(self, name):
        other = self.name != name
        if self.count and other:                   # undo then redo: the order of the presses stays
            self.make()
        self.name, self.count = name, self.count + 1
        if other or self.count == 1 and (time.monotonic() - self.done_at) * 1000 > WAITED_MS:
            self.make()
        else:
            self.timer.start()

    def make(self):
        name, n, self.count = self.name, self.count, 0
        self.timer.stop()
        if n and getattr(self.session, "can_" + name)():
            getattr(self.session, name)(n)
        self.done_at = time.monotonic()


def bind(widget, session):
    """{key text: shortcut}; a press with nothing to take back does nothing."""
    out, presses = {}, Presses(widget, session)
    for step, key in KEYS:
        s = out[key] = QShortcut(QKeySequence(key), widget)
        s.setContext(Qt.WindowShortcut)
        s.activated.connect(lambda name=step: presses.press(name))
    return out
