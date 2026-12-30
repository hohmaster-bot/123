"""The parts of the new main screen (package 94; UI/DESIGN_SYSTEM.md, first part "Udobstvo").

The grid: a button is as wide as its COLUMN, never as its word (Button: Ignored policy); a word that does not fit loses its middle
and the hover says it whole. px(scale, name) = the sizes of layout_spec.json screen_new.px times the interface scale. The look of
every part comes from the style sheet: the property look (ns_look.py) and ns = "b" (26 px), "small" (22), "arrow", "dash", "flat", "number" of a button,
"cell" of a frame, "title" / "word" / "value" of a label."""
import shiboken6
from PySide6.QtCore import QEvent, QSize, Qt
from PySide6.QtGui import QFont, QFontMetrics, QPainter, QPalette
from PySide6.QtWidgets import QFrame, QGridLayout, QHBoxLayout, QLabel, QSizePolicy, QVBoxLayout, QWidget

from wp.i18n import abbreviations as ab
from wp.theme import qss
from wp.ui import components as cp
from wp.ui import link_text
from wp.ui import ns_look as lk
from wp.ui import skins
from wp.ui.hover_card import PROP
from wp.ui.layout_spec import SPEC
from wp.ui.ns_button import AIR, CORNER, KEEP_AIR, SMALLEST, Button     # noqa: F401 - the button of the grid

NEW = SPEC["screen_new"]
PX = NEW["px"]
DOWN, UP, LEFT, RIGHT, PLAY = "\u25be", "\u25b4", "\u25c0", "\u25b6", "\u25b8"
DOT = " \u00b7 "
LINES = (14, 19)                       # px at 100 %: the word and the number of a cell
WORD_LINE = 16                         # px at 100 %: the word over a number between two arrows
CLOSER = -0.5                          # px: how much closer the letters of a word in a cell may stand
TAIL_GAP, YOU_PX, YOU_AT = 7, 13, 0.72       # px after a heading; "You" in the middle of the AC: its size and how low it stands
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
        self.full = ab.shown(str(text))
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


class CellWord(Elided):
    """The words of a cell (package 100): they keep off its edge and its cut corners: one size smaller, then closer; only then up to the edge."""

    def _fit(self):
        """What is cut is measured in the smaller letters."""
        got, room = "", max(1, self.contentsRect().width())
        for words in (self.full, self.short) if self.short else (self.full,):
            meter = QFontMetrics(self.face(words))
            if meter.horizontalAdvance(words) <= room:
                got = words
                break
        got = got or meter.elidedText(words, self.mode, room)
        if got != QLabel.text(self):
            QLabel.setText(self, got)
        if self.property(PROP) is None:
            self.setToolTip(self.full if got != self.full else "")

    def face(self, words=None):
        f, words = QFont(self.font()), QLabel.text(self) if words is None else words
        room = self.width() - 2 * lk.size(KEEP_AIR + (CORNER if skins.now() is not None else 0))
        wide = QFontMetrics(f).horizontalAdvance(words)
        if wide > room and words:
            if f.pixelSize() > SMALLEST:
                f.setPixelSize(f.pixelSize() - 1)
                wide = QFontMetrics(f).horizontalAdvance(words)
            if wide > room:
                f.setLetterSpacing(QFont.AbsoluteSpacing, max(CLOSER, (room - wide) / len(words)))
        return f

    def paintEvent(self, _event):
        if skins.now() is not None and self.parent() is not None and self.parent().property("you") is True:
            return                                   # the middle of the AC is one picture (cell_skin)
        p = QPainter(self)
        p.setFont(self.face())
        p.setPen(self.palette().color(QPalette.WindowText))
        p.drawText(self.contentsRect(), self.alignment() | Qt.TextSingleLine, QLabel.text(self))
        p.end()


class Title(QLabel):
    """A heading; a skin draws a line with its ornament from its end to the edge of its place (package 100)."""

    def paintEvent(self, event):
        super().paintEvent(event)
        if self.wordWrap() or not self.text():
            return
        p = QPainter(self)
        if skins.now() is None:                   # package 101, B6: a thin line under the heading, over its whole place
            if self.property("section") is not True:
                p.fillRect(0, self.height() - 1, self.width(), 1, lk.ink("heading_line"))
            p.end()
            return
        skins.now().tail(p, self.fontMetrics().horizontalAdvance(self.text()) + TAIL_GAP, self.width() - 1, self.height() / 2 + 1)
        p.end()


def label(text="", ns="word", align=None):
    w = (Title if ns == "title" and align is None else QLabel)(ab.shown(str(text)))
    w.setProperty("ns", ns)
    w.setTextFormat(Qt.PlainText)
    if align is not None:
        w.setAlignment(align | Qt.AlignVCenter)
    return link_text.dress(w)              # package 102, A6: an address in a description can be pressed


LEFT_ARROW = "\u2190"


def section(text):
    """The heading of a part of a list: bold on a filled strip over the whole width (package 101, B6)."""
    w = label(text, "title")
    w.setProperty("section", True)
    return w


def framed(text, tone=""):
    """An important number that is only read: a sunken frame with equal edges, never the shape of a button (package 101, B6)."""
    w = label(text, "framed", Qt.AlignCenter)
    w.setProperty("tone", tone)
    w.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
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
    b = Button("", "arrow", look=lk.COUNT)
    b.sign = lk.LEFT if sign == LEFT else lk.RIGHT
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


def cell_skin(w):
    """A cell in the look of the skin; False = it is calm: the style sheet paints it."""
    if skins.now() is None:
        return False
    p = QPainter(w)
    if w.property("you") is True:                    # the middle of the AC: the instrument of the skin round "You"
        look, f, at = skins.now(), QFont(w.font()), round(w.height() * YOU_AT)
        look.you(p, w.rect())
        f.setPixelSize(lk.size(YOU_PX))
        f.setWeight(QFont.Bold)
        p.setFont(f)
        p.setPen(look.q(look.YOU))
        high = QFontMetrics(f).height()
        p.drawText(0, at - high // 2, w.width(), high, Qt.AlignCenter, w.value.full)
    elif w.property("ns") == "cell":
        skins.now().cell(p, w.rect(), skins.state(w, on=w.property("chosen") in (True, "true")), w.property("look") == lk.ACT)
    p.end()
    return True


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
        self.word, self.value = CellWord("", "word"), CellWord("", "value", Qt.ElideMiddle)
        self.value.setAlignment(Qt.AlignCenter)
        self.word.setAlignment(Qt.AlignCenter)
        self.lay.addStretch(1)
        self.lay.addWidget(self.word)
        self.lay.addWidget(self.value)
        self.lay.addStretch(1)

    def minimumSizeHint(self):
        return QSize(1, super().minimumSizeHint().height())

    def setFixedHeight(self, h):
        """The two lines lie close: the thick lower edge of a key takes no part of a digit."""
        super().setFixedHeight(h)
        for w, line in ((self.word, LINES[0]), (self.value, LINES[1])):
            w.setFixedHeight(lk.size(line))

    def put(self, word, value, tone=""):
        self.word.put(word)
        self.word.setVisible(bool(word))
        self.value.put(str(value))
        paint(self.value, "tone", tone)

    def paintEvent(self, event):
        if not cell_skin(self):
            super().paintEvent(event)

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
        self.value.setFixedHeight(px(scale, "arrow_h"))              # package 97: the line is as high in every font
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
