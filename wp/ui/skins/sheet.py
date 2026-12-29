"""A frame of the program (package 97): in a calm theme an ordinary QFrame with its style sheet, in a skin its background is painted by the painter.
NAMES = the object names that have a background: another name (a bare part of Lite) stays without one."""
from PySide6.QtCore import QRect
from PySide6.QtGui import QPainter
from PySide6.QtWidgets import QFrame

from wp.ui import skins

PLATE = "plate"
NAMES = {"block": "panel", "strip": "strip", "hint": "hint", "number_card": "card", "small_card": "card", "panel": "panel"}


class Sheet(QFrame):
    pid = ""                               # a block of the layout: some have an ornament of their own

    def skin_kind(self):
        return self.pid or NAMES.get(self.objectName(), "")

    def paintEvent(self, event):
        if skins.now() is None:
            return super().paintEvent(event)
        if self.objectName() not in NAMES:
            return None
        p = QPainter(self)
        skins.frame(self, p, self.skin_kind())
        if self.property("editing") in (True, "true"):               # the frame of the layout editor stays seen
            skins.now().editing(p, QRect(0, 0, self.width(), self.height()))
        return p.end()


def sheet(name="block", parent=None):
    out = Sheet(parent)
    out.setObjectName(name)
    return out
