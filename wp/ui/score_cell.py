"""The numbers seen at one glance (package 84): round, pain, morale, OT - a small word and a number;
in combat the number is as large as the numbers of the AC. The colour says what the word and the sign already say:
pain above 0 = danger and heavier, a morale bonus = good, a penalty = bad, OT above 0 = warning."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QWidget

from wp.theme import qss
from wp.ui import components as cp

ROUND, PAIN, MORALE, OT = "round", "pain", "morale", "ot"
GAP = 4                                # px between the word and its number


def tone(nid, value):
    """"" quiet, else "danger" / "good" / "bad" / "warn": the object name of the number."""
    try:
        n = int(str(value).replace("\u2212", "-"))
    except ValueError:
        return ""
    if nid == PAIN:
        return "danger" if n > 0 else ""
    if nid == MORALE:
        return "good" if n > 0 else "bad" if n < 0 else ""
    if nid == OT:
        return "warn" if n > 0 else ""
    return ""


def number_name(nid, value, large):
    """The object name of the number's label: its size and its tone."""
    got = tone(nid, value)
    return ("big" if large else "value") + ("_" + got if got else "")


class ScoreCell(QWidget):
    """One part, "word number": never smaller than the least click area."""
    LEAST = int(qss.load_shell()["min_target"])

    def __init__(self, nid, on_click):
        super().__init__()
        self.nid, self.on_click = nid, on_click
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumSize(self.LEAST, self.LEAST)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(GAP)
        self.word, self.number = QLabel(), QLabel()
        self.word.setObjectName("muted")
        for w in (self.word, self.number):
            lay.addWidget(w)

    def put(self, word, value, large, plain=""):
        """plain: an object name of its own for the number (an overloaded weight), else by the tone."""
        self.word.setText(word)
        self.number.setText(value)
        self.setObjectName(plain)
        names = ((self.number, plain or number_name(self.nid, value, large)), (self.word, plain or "muted"))
        for label, name in names:
            if label.objectName() != name:
                label.setObjectName(name)
                cp.repolish(label)

    def text(self):
        return "%s %s" % (self.word.text(), self.number.text())

    def mouseReleaseEvent(self, event):
        self.on_click(self.nid, event.button())
        super().mouseReleaseEvent(event)
