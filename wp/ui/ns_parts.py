"""Two parts of the new main screen made of several buttons (package 94B, ux5 K1): Strip = one of several, Counter = a number between
two arrows with its name."""
from PySide6.QtCore import QEvent, QSize, Qt
from PySide6.QtGui import QPainter
from PySide6.QtWidgets import QFrame, QHBoxLayout, QSizePolicy, QWidget

from wp.ui import components as cp
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import ns_width as nw
from wp.ui import skins
from wp.ui.flow_layout import FlowLayout


class Strip(QFrame):
    """One of several, one is always on: a sunken strip, the parts touch one another (look "pick")."""

    def __init__(self, on_pick, ns="b"):
        super().__init__()
        self.setProperty("look", lk.PICK)
        self.on_pick, self.ns, self.parts, self.now = on_pick, ns, {}, None
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        self.lay = QHBoxLayout(self)
        self.lay.setContentsMargins(2, 2, 2, 2)
        self.lay.setSpacing(0)

    def put(self, parts, now):
        """parts = ((key, words), ...)."""
        if tuple(k for k, _t in parts) != tuple(self.parts):
            cp.drop_focus(self)
            nk.clear(self.lay)
            self.parts = {}
            for key, _text in parts:
                b = self.parts[key] = nk.Button("", self.ns, look=lk.PICK)
                b.setCheckable(True)
                b.clicked.connect(lambda _=False, k=key: self.press(k))
                b.installEventFilter(self)
                self.lay.addWidget(b, 1)
        for i, (key, text) in enumerate(parts):
            self.parts[key].setText(text)
        self.choose(now)
        return self

    def choose(self, key):
        self.now = key
        for i, (k, b) in enumerate(self.parts.items()):
            b.setChecked(k == key)
            if k == key:
                b.setAccessibleName("%s, %s, %d / %d" % (b.text(), lk.INK["chosen"], i + 1, len(self.parts)))
        self.update()

    def press(self, key):
        """A press on the chosen part does nothing."""
        same = key == self.now
        self.choose(key)
        if not same:
            self.on_pick(key)

    def set_scale(self, scale):
        self.setFixedHeight(nk.px(scale, "series_h" if self.ns == "small" else "button"))

    def eventFilter(self, w, event):
        if event.type() == QEvent.KeyPress and event.key() in (Qt.Key_Left, Qt.Key_Right):
            keys = [k for k, b in self.parts.items() if b.isEnabled() and not b.isHidden()]
            at = next((i for i, k in enumerate(keys) if self.parts[k] is w), 0)
            to = keys[max(0, min(len(keys) - 1, at + (1 if event.key() == Qt.Key_Right else -1)))]
            self.parts[to].setFocus()
            self.press(to)
            return True
        return super().eventFilter(w, event)

    def paintEvent(self, event):
        """A thin line between two parts that are not chosen."""
        if skins.now() is None:
            super().paintEvent(event)
        else:
            q = QPainter(self)
            skins.now().strip(q, self.rect())
            q.end()
        there = [b for b in self.parts.values() if not b.isHidden()]
        p, high = QPainter(self), lk.size(12)
        for a, b in zip(there, there[1:]):
            if not a.isChecked() and not b.isChecked():
                p.fillRect(b.x(), (self.height() - high) // 2, 1, high, lk.ink("border"))
        p.end()

    def minimumSizeHint(self):
        return QSize(1, super().minimumSizeHint().height())


class Levels(Strip):
    """The digits 0..N of a level (package 100, ux11_drives): those below the chosen one are filled. A press only asks: the strip shows what the
    hero has, so a refusal changes nothing; the arrows of the keyboard move the focus and press nothing (a level costs comfort)."""
    FILLED = 0.35

    def __init__(self, on_pick):
        super().__init__(on_pick, "digit")
        self.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)

    def sizeHint(self):
        return QSize(self.minimumWidth(), self.minimumHeight())

    def press(self, key):
        self.choose(self.now)
        if key != self.now:
            self.on_pick(key)

    def eventFilter(self, w, event):
        if event.type() == QEvent.KeyPress and event.key() in (Qt.Key_Left, Qt.Key_Right):
            keys = [k for k, b in self.parts.items() if b.isEnabled()]
            at = next((i for i, k in enumerate(keys) if self.parts[k] is w), 0)
            self.parts[keys[max(0, min(len(keys) - 1, at + (1 if event.key() == Qt.Key_Right else -1)))]].setFocus()
            return True
        return False

    def paintEvent(self, event):
        super().paintEvent(event)
        p, color = QPainter(self), lk.ink("accent")
        color.setAlphaF(self.FILLED)
        for key, b in self.parts.items():
            if key < (self.now or 0):
                p.fillRect(b.geometry(), color)
        p.end()


class Numbers(FlowLayout):
    """The important numbers of a page side by side: "Attention [3]   Comfort [4 / 10]" (package 101, B6); more = widgets beside a number."""

    def put(self, made):
        """made = ((key, word, number, tone, (widget, ...)), ...)."""
        nk.clear(self)
        self.kept = {}
        for key, word, number, tone, more in made:
            w = QWidget()
            w.setObjectName("list_inner")
            lay = QHBoxLayout(w)
            lay.setContentsMargins(0, 0, nk.px(lk.INK["scale"], "col_gap"), 0)
            lay.setSpacing(nk.px(lk.INK["scale"], "between_x"))
            lay.addWidget(nk.label(word, "framed_word"))
            self.kept[key] = nk.framed(str(number), tone)
            lay.addWidget(self.kept[key])
            for x in more:
                x.ensurePolished()
                x.setFixedWidth(nw.natural(x, 0))
                lay.addWidget(x)
            self.addWidget(w)


class Thin(QWidget):
    """A thin bar: how far a counter has come; tone = the colour of its end."""

    def __init__(self, part, tone=""):
        super().__init__()
        self.part, self.tone = max(0.0, min(1.0, float(part))), tone
        self.setFixedHeight(lk.size(6))

    def paintEvent(self, _event):
        p = QPainter(self)
        p.fillRect(self.rect(), lk.ink("trough"))
        p.fillRect(0, 0, round(self.width() * self.part), self.height(), lk.ink({"bad": "stat_bad", "good": "stat_good"}.get(self.tone, "accent")))
        p.end()


class Facts(nk.Elided):
    """"20 x3 . 80 ft . lucky 18+": no room = first the distance goes, then the words of the mode; both stay in the hover."""

    brief = ""                             # package 95R: the number of the throw alone, where the whole sum has no room

    def __init__(self, crit, reach="", mode=""):
        self.parts = [x for x in ((crit, False), (reach, False), (mode, True)) if x[0]]
        self.crit, self.reach, self.said = crit, reach, mode
        super().__init__(nk.DOT.join(t for t, _m in self.parts), "word")

    def shown(self):
        m, room = self.fontMetrics(), self.contentsRect().width()
        for out in (self.parts, [x for x in self.parts if x[0] != self.reach], self.parts[:1]):
            if m.horizontalAdvance(nk.DOT.join(t for t, _m in out)) <= room:
                return out
        return [(self.brief, True)] if self.brief else self.parts[:1]

    def cut(self):
        return self.fontMetrics().horizontalAdvance(self.crit) > self.contentsRect().width()

    def _fit(self):
        self.setToolTip(self.full if self.toolTip() == "" and len(self.parts) > 1 and self.shown() != self.parts else self.toolTip())
        self.update()

    def paintEvent(self, _event):
        p, x, m = QPainter(self), 0, self.fontMetrics()
        for i, (text, strong) in enumerate(self.shown()):
            words = (nk.DOT if i else "") + text
            if i:
                p.setPen(lk.ink("muted"))
                p.drawText(x, 0, self.width(), self.height(), Qt.AlignLeft | Qt.AlignVCenter, nk.DOT)
                x += m.horizontalAdvance(nk.DOT)
                words = text
            p.setPen(lk.ink("text" if strong else "muted"))
            p.drawText(x, 0, self.width() - x, self.height(), Qt.AlignLeft | Qt.AlignVCenter, words)
            x += m.horizontalAdvance(words)
        p.end()


class Counter(QFrame):
    """"Name | < 4 >": the name opens the card, the arrows and the wheel change the number (look "count")."""

    def __init__(self, on_step, on_card):
        super().__init__()
        self.setProperty("look", lk.COUNT)
        self.on_step, self.on_card = on_step, on_card
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        self.setCursor(Qt.PointingHandCursor)
        self.lay = QHBoxLayout(self)
        self.lay.setSpacing(0)
        self.name = nk.Elided("", "line")
        self.minus, self.plus = nk.arrow(nk.LEFT, lambda: on_step(-1)), nk.arrow(nk.RIGHT, lambda: on_step(1))
        self.value = nk.label("", "count", Qt.AlignHCenter)
        for b in (self.minus, self.plus):
            b.setProperty("inside", True)
        self.lay.addWidget(self.name, 1)
        for w in (self.minus, self.value, self.plus):
            self.lay.addWidget(w)

    def put(self, name, value, least=True, most=False, on=None):
        """least / most = the number stands at its end: that arrow is grey."""
        self.name.put(name)
        self.value.setText(str(value))
        self.minus.setEnabled(not least)
        self.plus.setEnabled(not most)
        nk.paint(self, "on", bool(value) if on is None else bool(on))
        self.setAccessibleName("%s %s" % (name, value))
        return self

    def paintEvent(self, event):
        if skins.now() is None:
            return super().paintEvent(event)
        p, yes = QPainter(self), (True, "true")
        skins.now().counter(p, self.rect(), self.property("on") in yes, self.property("idle") in yes, self.underMouse())
        return p.end()

    def text(self):
        return "%s %s" % (self.name.full, self.value.text())

    def set_scale(self, scale):
        self.lay.setContentsMargins(max(1, round(6 * scale)), 1, 1, 1)
        for b in (self.minus, self.plus):
            b.setFixedSize(max(1, round(19 * scale)), nk.px(scale, "button") - 2)
        self.value.setFixedSize(max(1, round(22 * scale)), nk.px(scale, "button") - 2)
        self.setFixedHeight(nk.px(scale, "button"))

    def wheelEvent(self, event):
        up = event.angleDelta().y() > 0
        if (self.plus if up else self.minus).isEnabled():
            self.on_step(1 if up else -1)
        event.accept()

    def mouseReleaseEvent(self, event):
        super().mouseReleaseEvent(event)
        if self.rect().contains(event.position().toPoint()):
            self.on_card(event.button())

    def minimumSizeHint(self):
        return QSize(1, super().minimumSizeHint().height())
