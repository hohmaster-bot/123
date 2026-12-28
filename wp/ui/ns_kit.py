"""The parts of the new main screen (package 94; UI/DESIGN_SYSTEM.md, first part "Udobstvo").

The grid: a button is as wide as its COLUMN, never as its word (Button: Ignored policy); a word that does not fit loses its middle
and the hover says it whole. px(scale, name) = the sizes of layout_spec.json screen_new.px times the interface scale. The look of
every part comes from the style sheet: the property ns = "b" (26 px), "small" (22), "arrow", "dash", "flat", "number" of a button,
"cell" of a frame, "title" / "word" / "value" of a label."""
import shiboken6
from PySide6.QtCore import QEvent, QSize, Qt, Signal
from PySide6.QtGui import QFontMetrics, QIcon
from PySide6.QtWidgets import (QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton, QSizePolicy, QStyle, QStyleOptionButton,
                               QStylePainter, QToolTip, QVBoxLayout, QWidget)

from wp.theme import qss
from wp.ui import components as cp
from wp.ui.hover_card import PROP
from wp.ui.layout_spec import SPEC

NEW = SPEC["screen_new"]
PX = NEW["px"]
DOWN, UP, LEFT, RIGHT, PLAY = "\u25be", "\u25b4", "\u25c0", "\u25b6", "\u25b8"
DOT = " \u00b7 "
AIR = 6                                # px of a button that its word never takes: the border and the smallest padding, both sides
REPEAT_AFTER, REPEAT = 400, 90         # ms: a held arrow


def px(scale, name):
    v = PX[name]
    return [max(1, round(x * scale)) for x in v] if isinstance(v, list) else max(1, round(v * scale))


def paint(w, name, value):
    """A property the style sheet looks at."""
    if w.property(name) != value:
        w.setProperty(name, value)
        cp.repolish(w)
    return w


class Button(QPushButton):
    """A button of the grid. asked = the right button of the mouse (the card)."""
    asked = Signal()
    wide, short = 0, ""

    def __init__(self, text="", ns="b", kind=""):
        super().__init__(text)
        self.setProperty("ns", ns)
        if kind:
            cp.kind(self, kind)
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)

    def setFixedWidth(self, w):
        """A layout gives no width of its own to an Ignored thing, whatever its least width is."""
        self.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.wide = w
        super().setFixedWidth(w)

    def setFixedSize(self, w, h):
        self.setFixedWidth(w)
        super().setFixedHeight(h)

    def sizeHint(self):
        """The style sheet takes the least width back when it dresses the button: the layout asks here."""
        got = super().sizeHint()
        return QSize(self.wide, got.height()) if self.wide else got

    def room(self):
        return self.contentsRect().width() - AIR - (self.iconSize().width() + AIR if self.pictured() else 0)

    def pictured(self):
        """The picture is drawn: it goes when the word (its short form) has no room beside it."""
        if self.icon().isNull():
            return False
        words = QFontMetrics(self.font()).horizontalAdvance(self.short or self.text())
        free = self.contentsRect().width() - AIR
        return words <= free - self.iconSize().width() - AIR or words > free

    def shown_text(self):
        """The whole text, else its short form (short), else the middle goes."""
        m, room = QFontMetrics(self.font()), self.room()
        words = self.short if self.short and m.horizontalAdvance(self.text()) > room else self.text()
        return m.elidedText(words, Qt.ElideMiddle, room)

    def cut(self):
        return self.shown_text() not in (self.text(), self.short)

    def minimumSizeHint(self):
        return QSize(self.wide or 1, super().minimumSizeHint().height())

    def paintEvent(self, _event):
        p, o = QStylePainter(self), QStyleOptionButton()
        self.initStyleOption(o)
        o.text = self.shown_text().replace("&", "&&")
        if not self.pictured():
            o.icon = QIcon()
        p.drawControl(QStyle.CE_PushButton, o)

    def event(self, event):
        if event.type() == QEvent.ToolTip and self.shown_text() != self.text() and self.property(PROP) is None:
            tip = self.toolTip()
            QToolTip.showText(event.globalPos(), self.text() + ("\n" + tip if tip else ""), self)
            return True
        return super().event(event)

    def mouseReleaseEvent(self, event):
        super().mouseReleaseEvent(event)
        if event.button() == Qt.RightButton and self.rect().contains(event.position().toPoint()):
            self.asked.emit()


class Elided(QLabel):
    """A line of words as wide as its place: the end goes, the hover says the whole."""

    def __init__(self, text="", ns="word", mode=Qt.ElideRight):
        super().__init__()
        self.full, self.mode, self.short = "", mode, ""     # short = the words of a narrow place
        self.setProperty("ns", ns)
        self.setTextFormat(Qt.PlainText)
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        self.setMinimumWidth(1)
        self.put(text)

    def setFixedWidth(self, w):
        self.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)
        super().setFixedWidth(w)

    def put(self, text):
        self.full = str(text)
        self._fit()

    def _fit(self):
        meter, room = QFontMetrics(self.font()), max(1, self.contentsRect().width())
        got = self.short if self.short and meter.horizontalAdvance(self.full) > room else self.full
        got = meter.elidedText(got, self.mode, room)
        if got != super().text():
            super().setText(got)
        if self.property(PROP) is None:
            self.setToolTip(self.full if got != self.full else "")

    def cut(self):
        return super().text() not in (self.full, self.short or self.full)

    def minimumSizeHint(self):
        return QSize(1, super().minimumSizeHint().height())

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._fit()

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() in (QEvent.FontChange, QEvent.StyleChange):
            self._fit()


def label(text="", ns="word", align=None):
    w = QLabel(text)
    w.setProperty("ns", ns)
    w.setTextFormat(Qt.PlainText)
    if align is not None:
        w.setAlignment(align | Qt.AlignVCenter)
    return w


class Number(QLabel):
    """A number at the right edge of its place; press (any button of the mouse) = its card."""
    press = None

    def __init__(self, text="", ns="value"):
        super().__init__(text)
        self.setProperty("ns", ns)
        self.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

    def mouseReleaseEvent(self, event):
        super().mouseReleaseEvent(event)
        if self.press is not None and event.button() in (Qt.LeftButton, Qt.RightButton) and self.rect().contains(event.position().toPoint()):
            self.press()


def alive(w):
    """A panel that stands on the board dies with the board, maybe before the block it belongs to."""
    return shiboken6.isValid(w)


def line():
    w = QFrame()
    w.setObjectName("ns_line")
    return w


def arrow(sign, slot, tip=""):
    """An arrow beside a number: a press = 1, held = again and again."""
    b = Button(sign, "arrow")
    b.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
    b.setAutoRepeat(True)
    b.setAutoRepeatDelay(REPEAT_AFTER)
    b.setAutoRepeatInterval(REPEAT)
    b.setToolTip(tip)
    b.clicked.connect(lambda _=False: slot())
    return b


def fit(w, width):
    """So wide."""
    if w.width() != width or w.minimumWidth() != width:
        w.setFixedWidth(width)


def high(rows):
    """So many rows of buttons at 100 %."""
    return max(0, rows * (PX["button"] + PX["between_y"]) - PX["between_y"])


class Grid(QWidget):
    """Rows of things on equal columns; an uneven row keeps an empty place."""

    def __init__(self, columns=None):
        super().__init__()
        self.setObjectName("list_inner")
        self.columns = columns or PX["grid"]
        self.lay = QGridLayout(self)
        self.lay.setContentsMargins(0, 0, 0, 0)
        for c in range(self.columns):
            self.lay.setColumnStretch(c, 1)
        self.at, self.things = 0, []

    def set_scale(self, scale):
        self.lay.setHorizontalSpacing(px(scale, "between_x"))
        self.lay.setVerticalSpacing(px(scale, "between_y"))

    def put(self, w, span=1, place=None):
        """The next free place, or the column `place` of this row (the last one = "far from the others")."""
        r, c = divmod(self.at, self.columns)
        if place is not None:
            r, c = (r if place >= c else r + 1), place
        elif c + span > self.columns:
            r, c = r + 1, 0
        self.lay.addWidget(w, r, c, 1, span)
        self.at = r * self.columns + c + span
        self.things.append(w)
        w.show()
        return w

    def next_row(self):
        self.at = -(-self.at // self.columns) * self.columns

    def rows(self):
        return -(-self.at // self.columns)

    def clear(self):
        cp.drop_focus(self)
        for w in self.things:
            self.lay.removeWidget(w)
            w.hide()
            w.setParent(None)
            w.deleteLater()
        self.at, self.things = 0, []


class Cell(QFrame):
    """A frame with a word above and a number below; left = the action, right = the card."""

    def __init__(self, on_left=None, on_right=None, ns="cell"):
        super().__init__()
        self.setProperty("ns", ns)
        self.on_left, self.on_right = on_left, on_right or on_left
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        self.setCursor(Qt.PointingHandCursor)
        self.lay = QVBoxLayout(self)
        self.lay.setContentsMargins(1, 0, 1, 0)
        self.lay.setSpacing(0)
        self.word, self.value = Elided("", "word"), Elided("", "value", Qt.ElideMiddle)
        self.value.setAlignment(Qt.AlignCenter)
        self.word.setAlignment(Qt.AlignCenter)
        self.lay.addStretch(1)
        self.lay.addWidget(self.word)
        self.lay.addWidget(self.value)
        self.lay.addStretch(1)

    def minimumSizeHint(self):
        return QSize(1, super().minimumSizeHint().height())

    def put(self, word, value, tone=""):
        self.word.put(word)
        self.word.setVisible(bool(word))
        self.value.put(str(value))
        paint(self.value, "tone", tone)

    def text(self):
        return ("%s %s" % (self.word.full, self.value.full)).strip()

    def mouseReleaseEvent(self, event):
        if self.rect().contains(event.position().toPoint()):
            act = {Qt.LeftButton: self.on_left, Qt.RightButton: self.on_right}.get(event.button())
            if act is not None:
                act()
        super().mouseReleaseEvent(event)


class Stepper(QWidget):
    """A number between two arrows."""

    def __init__(self, on_step, ns="value", before=True):
        super().__init__()
        self.lay = QHBoxLayout(self)
        self.lay.setContentsMargins(0, 0, 0, 0)
        self.minus, self.plus = arrow(LEFT, lambda: on_step(-1)), arrow(RIGHT, lambda: on_step(1))
        self.value = label("", ns, Qt.AlignHCenter)
        for w in (self.minus, self.value, self.plus):
            self.lay.addWidget(w)

    def set_scale(self, scale, least=0, near=False):
        self.lay.setSpacing(1 if near else max(1, round(4 * scale)))
        for b in (self.minus, self.plus):
            b.setFixedWidth(px(scale, "arrow_w"))
        if least:
            self.value.setMinimumWidth(round(least * scale))

    def put(self, text, tone=""):
        self.value.setText(str(text))
        paint(self.value, "tone", tone)


def clear(lay, keep=()):
    """Everything out of a layout, deleted; `keep` = the widgets that will be used again (only taken out)."""
    for w in keep:
        lay.removeWidget(w)
    while lay.count():
        item = lay.takeAt(0)
        if item.layout() is not None:
            clear(item.layout())
        elif item.widget() is not None:
            w = item.widget()
            w.hide()
            w.setParent(None)
            w.deleteLater()


def margins(lay, scale, x="pad_x", y="pad_y"):
    lay.setContentsMargins(px(scale, x), px(scale, y), px(scale, x), px(scale, y))


def store(block):
    """The parts of the former arrangement go out of sight; they stay alive (their methods are used by the menus)."""
    box, hidden = block.box, QWidget(block)
    hidden.hide()
    lay = QVBoxLayout(hidden)
    while box.count():
        item = box.takeAt(0)
        if item.widget() is not None:
            lay.addWidget(item.widget())
        elif item.layout() is not None:
            item.layout().setParent(None)
            lay.addLayout(item.layout())
    return hidden


SIZES = qss.load_shell()["grid"]
