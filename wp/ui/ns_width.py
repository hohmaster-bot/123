"""How wide a small window is (package 94B R13): as its widest row + 18 px, never a width of its own. natural(x) = the px a widget or a
layout needs to show every word whole."""
from PySide6.QtGui import QFont, QFontMetrics
from PySide6.QtWidgets import QBoxLayout, QGridLayout, QLabel, QLineEdit, QScrollArea, QWidget

from wp.ui import ns_kit as nk

EDGE, LEAST = 18, 154
LIST, NUMBERS, WORDS, WORDS_LEAST = 700, 700, 320, 260     # px at 100 %: a list, rows with numbers (package 101, A5: as wide as the longest line; no line is longer), running text, more than two lines
FIELD = 72                             # px at 100 %: a field to type in
GAP = 24                               # px at 100 %: at most so much between a name and its number
ONE, TWO = 12, 24                      # so many buttons in one column; in two; more = with a field to find


def words(text):
    """How wide a line of text is in the window of now: for a widget that has no window yet and so no style sheet (package 97)."""
    f = QFont(str(nk.lk.INK.get("font_family", "")))
    f.setPixelSize(int(float(nk.lk.INK.get("font_body", 13))))
    return QFontMetrics(f).horizontalAdvance(text) + 4


def natural(x, words):
    """words = the px a running text may take."""
    if x is None:
        return 0
    if isinstance(x, QBoxLayout):
        seen = [i for i in range(x.count()) if not _hidden(x.itemAt(i))]
        got = [natural(_of(x.itemAt(i)), words) for i in seen]
        m = x.contentsMargins()
        if len([i for i in seen if x.stretch(i)]) > 1:                   # equal columns: each as wide as the widest
            top = max(g for g, i in zip(got, seen) if x.stretch(i))
            got = [top if x.stretch(i) else g for g, i in zip(got, seen)]
        across = x.direction() in (QBoxLayout.LeftToRight, QBoxLayout.RightToLeft)
        return (sum(got) + max(0, x.spacing()) * max(0, len(got) - 1) if across else max(got, default=0)) + m.left() + m.right()
    if isinstance(x, QGridLayout):
        got = [(natural(_of(x.itemAt(i)), words), x.getItemPosition(i)[3]) for i in range(x.count()) if not _hidden(x.itemAt(i))]
        n = x.columnCount()
        return max((w // span for w, span in got), default=0) * n + max(0, x.horizontalSpacing()) * (n - 1)
    if isinstance(x, nk.Button):
        x.ensurePolished()
        return x.wide or QFontMetrics(x.face()).horizontalAdvance(x.text()) + sum(x.sides()) + (0 if x.icon().isNull() else x.iconSize().width() + nk.AIR) + 4
    if isinstance(x, nk.Elided):
        x.ensurePolished()
        return QFontMetrics(x.font()).horizontalAdvance(x.full) + 2
    if isinstance(x, QLabel):
        x.ensurePolished()
        if x.wordWrap():
            return min(words, max((QFontMetrics(x.font()).horizontalAdvance(t) + 4 for t in x.text().split("\n")), default=0))
        return x.sizeHint().width()
    if isinstance(x, QLineEdit):
        return nk.lk.size(FIELD)
    if isinstance(x, QScrollArea):
        return natural(x.widget(), words)
    if isinstance(x, QWidget):
        return natural(x.layout(), words) if x.layout() is not None else x.sizeHint().width()
    return 0


def _of(item):
    return item.widget() or item.layout()


def _hidden(item):
    return item.widget() is not None and item.widget().isHidden() and item.widget().testAttribute(nk.Qt.WA_WState_ExplicitShowHide)


def wide(card, least):
    """The width of a card with this content."""
    s = lambda n: round(n * card.scale)
    text = s(WORDS) - s(EDGE)
    got = natural(card.outer, text) + s(EDGE) - 2 * nk.px(card.scale, "pad_x") + 2
    most = s(NUMBERS) if card.rows else s(LIST)
    if card.notes and not card.rows and not card.buttons:
        most = s(WORDS)
    long = sum(QFontMetrics(card.font()).horizontalAdvance(t) for t in card.notes) > 2 * text
    return max(min(max(got, least, s(LEAST)), max(most, least)), s(WORDS_LEAST) if long else 0)
