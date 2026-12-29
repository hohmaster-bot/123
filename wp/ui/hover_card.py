"""The small card that a hover shows in the place of a tooltip (package 93 3.3, 3.5; the drawing of the usability designer): a table,
the names at the left, the numbers at the right, as wide as its words (package 94B R13: at most card_most px, a running text card_words px),
a row of card_row px. It
comes after DELAY ms and never lies over what it belongs to.

attach(widget, card, avoid=None, sides=ASIDE): card = wp/app/small_card.Card or a function that gives one when it is shown;
avoid = the widget it must not cover (its own one when left out). The words of the card stay the tooltip text of the widget (a
reader of the screen, the tests); the tooltip of Windows is not shown any more."""
from wp.ui.skins.sheet import Sheet
from itertools import count

from PySide6.QtCore import QEvent, QObject, QPoint, QRect, Qt, QTimer
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QGridLayout, QLabel, QVBoxLayout

import shiboken6

from wp.app import small_card as sc
from wp.i18n import abbreviations as ab
from wp.theme import qss

DELAY = 300                            # ms
AIR = 4                                # px between the card and what it belongs to
ASIDE, UNDER = ("right", "below", "left", "above"), ("below", "above", "right", "left")
SIZES = qss.load_shell()["cards"]
PROP = "hover_card"
EDGE, GAP, LEAST, SPAN, BORDER = 6, 8, 40, 3, 2      # px: the edge, between two columns, of a name; a whole row over the columns


def _label(text, name, right=False):
    w = QLabel(ab.shown(text))
    w.setObjectName(name)
    w.setTextFormat(Qt.PlainText)
    w.setAlignment((Qt.AlignRight if right else Qt.AlignLeft) | Qt.AlignVCenter)
    return w


class HoverCard(Sheet):
    def __init__(self, parent, card, toks=None):
        super().__init__(parent, Qt.ToolTip | Qt.FramelessWindowHint)
        self.setObjectName("small_card")
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.card, self.most, self.words, self.row = card, *(int(float((toks or SIZES).get(k, SIZES[k]))) for k in ("card_most", "card_words", "card_row"))
        lay = QVBoxLayout(self)
        lay.setContentsMargins(EDGE, AIR, EDGE, AIR)
        lay.setSpacing(0)
        self.names, self.grids = [], []
        for one in (card,) + tuple(card.more):
            self._table(lay, one)
        self.ensurePolished()
        for w in self.findChildren(QLabel):
            w.ensurePolished()
        if self._fit() > self.most:       # a long name gives way, never the number
            for name, rest in self.names:
                room = self.most - EDGE - EDGE - BORDER - rest()
                name.setText(name.fontMetrics().elidedText(name.text(), Qt.ElideRight, max(LEAST, room)))
            self._fit()

    @staticmethod
    def _numbers(columns):
        """The place of the columns with numbers."""
        n = max(len(c) for c in columns)
        return sum(GAP + max(c[i].sizeHint().width() for c in columns if len(c) > i) for i in range(n))

    def _fit(self):
        """As wide as the content (adjustSize never makes a window narrower than 200)."""
        for grid in self.grids:
            grid.invalidate()
        self.layout().invalidate()
        self.setFixedSize(self.sizeHint())
        return self.width()

    def _table(self, lay, card):
        grid = QGridLayout()
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(GAP)
        grid.setVerticalSpacing(0)
        grid.setColumnStretch(0, 1)
        lay.addLayout(grid)
        self.grids.append(grid)
        rows = ([sc.Row(card.head, True)] if card.head else []) + list(card.rows)
        columns = []
        for r, row in enumerate(rows):
            head = bool(card.head) and r == 0
            made = []
            for c, text in enumerate(row.cells):
                w = _label(text, "card_head" if head else "card_note" if not row.cells[0] else "card_bold" if row.bold or c else "card_name", bool(c))
                w.setMinimumHeight(self.row)
                grid.addWidget(w, r, c, 1, 1 if len(row.cells) > 1 else SPAN)
                made.append(w)
            columns.append(made[1:])
            self.names.append((made[0], (lambda: self._numbers(columns)) if made[1:] else (lambda: 0)))
        for text in card.notes:
            w = _label(text, "card_note")
            w.setWordWrap(True)
            w.setMaximumWidth(self.words - EDGE - EDGE)
            lay.addWidget(w)


def tokens_of(win):
    """The sizes of this window: the main one has tokens, Lite and its windows colors."""
    for name in ("tokens", "colors"):
        got = getattr(win, name, None)
        if isinstance(got, dict) and "card_row" in got:
            return got
    return SIZES


def place(size, avoid, screen, sides=ASIDE):
    """The point of a card of this size beside the rectangle `avoid` on the screen: the first side where it fits."""
    w, h = size.width(), size.height()
    x = min(max(avoid.left(), screen.left()), screen.right() - w + 1)
    y = min(max(avoid.top(), screen.top()), screen.bottom() - h + 1)
    at = {"right": QPoint(avoid.right() + 1 + AIR, y), "left": QPoint(avoid.left() - AIR - w, y),
          "below": QPoint(x, avoid.bottom() + 1 + AIR), "above": QPoint(x, avoid.top() - AIR - h)}
    return next((at[s] for s in sides if screen.contains(QRect(at[s], size))), at[sides[0]])


class _Watcher(QObject):
    """One for the program: the timer, the card that is shown."""

    def __init__(self):
        super().__init__()
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.setInterval(DELAY)
        self.timer.timeout.connect(self.show)
        self.over, self.shown = None, None

    def eventFilter(self, obj, event):
        t = event.type()
        if t == QEvent.ToolTip and obj.property(PROP) is not None:
            return True                        # the card speaks
        if t == QEvent.Enter and obj.property(PROP) is not None:
            self.hide()
            self.over = obj
            self.timer.start()
        elif t in (QEvent.Leave, QEvent.Hide, QEvent.MouseButtonPress, QEvent.Wheel) and obj is self.over:
            self.hide()
        return False

    def renew(self, widget):
        """The shown card of this widget follows its number (package 94 C6): the mouse rests, the number changed."""
        if widget is not self.over or self.shown is None or not shiboken6.isValid(self.shown):
            return None
        if card_of(widget) == self.shown.card:
            return self.shown
        self.shown.close()
        self.shown = None
        return self.show()

    def hide(self):
        self.timer.stop()
        if self.shown is not None and shiboken6.isValid(self.shown):
            self.shown.close()
        self.over = self.shown = None

    def show(self):
        obj = self.over
        if obj is None or not shiboken6.isValid(obj) or not obj.isVisible():
            return None
        made, avoid, sides = _OF.get(obj.property(PROP), (None, None, ASIDE))
        card = made() if callable(made) else made
        if card is None:
            return None
        win = obj.window()
        self.shown = HoverCard(win, card, tokens_of(win))
        avoid = avoid if avoid is not None and shiboken6.isValid(avoid) else obj
        screen = (obj.screen() or QGuiApplication.primaryScreen()).availableGeometry()
        self.shown.move(place(self.shown.size(), QRect(avoid.mapToGlobal(QPoint(0, 0)), avoid.size()), screen, sides))
        self.shown.show()
        return self.shown


_OF, WATCH, _NEXT = {}, [], count(1)       # the cards by the number that is the property of their widget


def card_of(widget):
    """The card of a widget now, or None (for the tests and the walks)."""
    made = _OF.get(widget.property(PROP), (None,))[0]
    return made() if callable(made) else made


def watcher():
    if not WATCH:
        WATCH.append(_Watcher())
    return WATCH[0]


def copy(source, widget):
    """The widget shows the card (or the tooltip) of another one."""
    got = _OF.get(source.property(PROP)) if source.property(PROP) is not None else None
    if got is None:
        widget.setToolTip(source.toolTip())
    else:
        attach(widget, *got)


def attach(widget, card, avoid=None, sides=ASIDE):
    """The widget gets this card (None = it has none any more: an ordinary tooltip again)."""
    key = widget.property(PROP)
    if card is None:
        if key is not None:
            _OF.pop(key, None)
            if watcher().over is widget:
                watcher().hide()
            widget.setProperty(PROP, None)
            widget.setToolTip("")
        return
    if key is None:
        key = next(_NEXT)
        widget.setProperty(PROP, key)
        widget.destroyed.connect(lambda _=None, k=key: _OF.pop(k, None))
        widget.installEventFilter(watcher())
    _OF[key] = (card, avoid, sides)
    if not callable(card):
        widget.setToolTip(sc.plain(card))
    watcher().renew(widget)
