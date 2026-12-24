"""Ctrl+Z / Ctrl+Y in a window of the program (package 84 L3): the main window and Lite, only while that window is the
active one; a text field keeps its own (Qt gives the field the key first)."""
from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence, QShortcut

KEYS = (("undo", "Ctrl+Z"), ("redo", "Ctrl+Y"), ("redo", "Ctrl+Shift+Z"))


def bind(widget, session):
    """{key text: shortcut}; a press with nothing to take back does nothing."""
    out = {}
    for step, key in KEYS:
        s = out[key] = QShortcut(QKeySequence(key), widget)
        s.setContext(Qt.WindowShortcut)
        s.activated.connect(lambda name=step: getattr(session, name)() if getattr(session, "can_" + name)() else None)
    return out
