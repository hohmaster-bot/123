"""The rows of the left column of the new main screen (package 94 B.3): ResRow = a resource with its bar, SupplyRow = a counted thing or
a pool: the name, an arrow, the number, an arrow."""
from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter
from PySide6.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout, QWidget

from wp.i18n import numbers as num
from wp.ui import ns_kit as nk
from wp.ui import skins
from wp.ui import tube_logic as tl
from wp.ui.resource_row import POOL, RES
from wp.ui.tube import Tube, color


class Press(QWidget):
    """A strip that hears both buttons of the mouse."""

    def __init__(self, press):
        super().__init__()
        self.press = press
        self.setCursor(Qt.PointingHandCursor)

    def mouseReleaseEvent(self, event):
        if event.button() in (Qt.LeftButton, Qt.RightButton) and self.rect().contains(event.position().toPoint()):
            self.press()
        super().mouseReleaseEvent(event)


class Mark(QFrame):
    """The mark of a resource: a small square; in a skin the form of its drawing (package 100)."""
    kind = tint = ""

    def paintEvent(self, event):
        if skins.now() is None:
            return super().paintEvent(event)
        p = QPainter(self)
        skins.now().mark(p, self.rect(), self.kind, self.tint)
        return p.end()


class ResRow(QWidget):
    """One resource: the row of 22 px and the bar of 14 px."""

    def __init__(self, block, rid, kind, name=""):
        super().__init__()
        self.block, self.rid, self.kind, self.own, self.data = block, rid, kind, name, {"current": 0, "max": 0}
        lay = self.lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(1)
        self.head = Press(lambda: block.open_card(rid, self.head))
        row = self.line = QHBoxLayout(self.head)
        row.setContentsMargins(0, 0, 0, 0)
        self.sign = Mark()
        self.name, self.mark = nk.Elided("", "line"), nk.label("", "word")
        self.stepper = nk.Stepper(lambda n: block.press(rid, "plus" if n > 0 else "minus"), "value")
        self.stepper.value.setAlignment(Qt.AlignCenter)
        for w, stretch in ((self.sign, 0), (self.name, 1), (self.mark, 0), (self.stepper.minus, 0), (self.stepper.plus, 0),
                           (self.stepper.value, 0)):
            row.addWidget(w, stretch)
        self.stepper.hide()
        self.value = self.stepper.value
        self.value.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.tube = Tube(rid, RES["tokens"].get(kind, POOL))
        self.tube.clicked.connect(lambda _r: block.open_card(rid, self.head))
        lay.addWidget(self.head)
        lay.addWidget(self.tube)

    def set_scale(self, scale):
        self.head.setFixedHeight(nk.px(scale, "res_row"))
        self.line.setSpacing(max(1, round(4 * scale)))
        side = round(10 * scale)
        self.sign.setFixedSize(side, side)
        for b in (self.stepper.minus, self.stepper.plus):
            b.setFixedSize(nk.px(scale, "arrow_w"), nk.px(scale, "arrow_h"))
        self.value.setMinimumWidth(nk.px(scale, "res_value"))

    def show_data(self, data, name, colors, scale, style, mark="", temp=0, step=0, temp_step=0):
        self.data = dict(data)
        cur, most = int(data["current"]), int(data["max"])
        self.setEnabled(not data.get("idle"))
        self.name.put(name)
        self.value.setText(num.of(cur, most))
        nk.paint(self.value, "tone", "danger" if cur < 0 else "warn" if tl.over_max(cur, most) else "")
        self.mark.setText(mark)
        self.mark.setVisible(bool(mark))
        high = nk.px(scale, "res_bar")
        self.tube.set_look(style, "big", dict(colors, target=high), 16777215, high)
        self.tube.set_values(cur, most, temp, step, temp_step)
        self.sign.kind, self.sign.tint = self.kind, color(colors.get(self.tube.token)).name()
        self.sign.setStyleSheet("background-color: %s; border-radius: %dpx;" % (self.sign.tint if skins.now() is None else "transparent", max(1, round(2 * scale))))


class SupplyRow(QWidget):
    """A thing that is counted: its name, an arrow, the number, an arrow."""

    def __init__(self, key, press, step):
        super().__init__()
        self.key = key
        lay = self.lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.head = Press(press)
        self.name = nk.Elided("", "line", Qt.ElideMiddle)
        inner = QHBoxLayout(self.head)
        inner.setContentsMargins(0, 0, 0, 0)
        inner.addWidget(self.name)
        self.stepper = nk.Stepper(step, "line")
        lay.addWidget(self.head, 1)
        lay.addWidget(self.stepper)

    def show_data(self, name, text, scale, may=(True, True), tip=""):
        self.setFixedHeight(nk.px(scale, "supply_row"))
        self.lay.setSpacing(max(1, round(4 * scale)))
        self.name.put(name)
        self.stepper.set_scale(scale, least=46)
        self.stepper.put(text)
        for b, on in zip((self.stepper.minus, self.stepper.plus), may):
            b.setEnabled(on)
            b.setFixedHeight(nk.px(scale, "arrow_h"))
        if tip:
            self.head.setToolTip(tip)
