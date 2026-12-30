"""Small parts of the creation window (package 82): texts, buttons, framed blocks of the design system, a page that
rebuilds itself without losing the focus and the scroll position."""
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (QAbstractSpinBox, QApplication, QFrame, QHBoxLayout, QLabel, QLineEdit, QPlainTextEdit, QScrollArea, QVBoxLayout,
                               QWidget)

from wp.app import creation_gifts as gifts
from wp.i18n import i18n
from wp.theme import qss
from wp.ui.skins.sheet import Sheet
from wp.ui import components as cp
from wp.ui import link_text
from wp.ui.ns_button import Word
from wp.ui.flow_layout import FlowLayout

LATER = 40                             # ms: the mouse is still down
SIGNS = 2                              # a text this short is a sign, not a word (UI)
TYPING = (QLineEdit, QAbstractSpinBox, QPlainTextEdit)
STRUCTURE = "makes_parts"              # the property of a field whose value makes other fields (the level, the rolled numbers)
FOCUS = "focus_key"                    # the property by which a rebuilt page finds the focused control again


def label(text="", name="", wrap=True):
    w = QLabel(text)
    if name:
        w.setObjectName(name)
    w.setWordWrap(wrap)
    w.setTextFormat(Qt.PlainText)
    return link_text.dress(w) if wrap else w


def button(text, on=None, key="", kind="", small=True, tip="", enabled=True, focus=""):
    """A button of the design system; on = what a click does (run on the next event: it may rebuild the page)."""
    b = Word(text)
    if len(text) <= SIGNS:             # a sign button is still not smaller than the least click area
        b.setMinimumWidth(int(qss.load_shell()["min_target"]))
    if key or kind:
        cp.kind(b, kind or cp.kind_of(key))
    b.setAutoDefault(False)            # Enter never presses a button by accident
    if tip:
        b.setToolTip(tip)
    b.setEnabled(enabled)
    if focus:
        b.setProperty(FOCUS, focus)
    if on is not None:
        b.clicked.connect(lambda _=False: QTimer.singleShot(0, b, on))
    return b


def frame(title=""):
    """(the framed block, its layout); the title in the style of a block title."""
    box = Sheet()
    box.setObjectName("block")
    lay = QVBoxLayout(box)
    if title:
        lay.addWidget(label(title, "block_title"))
    return box, lay


def tall():
    """(a part that scrolls only up and down, the layout inside it)."""
    area, inner = QScrollArea(), QWidget()
    lay = QVBoxLayout(inner)
    lay.setContentsMargins(0, 0, 0, 0)
    area.setFrameShape(QFrame.NoFrame)
    area.setWidgetResizable(True)
    area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    area.setWidget(inner)
    return area, lay


def flow(*widgets):
    """A row that wraps: a word is never cut."""
    w = QWidget()
    lay = FlowLayout(w)
    for x in widgets:
        lay.addWidget(x)
    return w


def pair(text, field):
    """A word and its field that stay together when a row wraps (package 92)."""
    w = QWidget()
    lay = QHBoxLayout(w)
    lay.setContentsMargins(0, 0, 0, 0)
    lay.addWidget(label(text, "", False))
    lay.addWidget(field)
    return w


def clear(layout):
    while layout.count():
        item = layout.takeAt(0)
        w, inner = item.widget(), item.layout()
        if w is not None:
            w.hide()
            w.deleteLater()
        elif inner is not None:
            clear(inner)


class Page(QWidget):
    """One step of the window: build(layout) fills it anew at every refresh, inside one scroll area."""

    def __init__(self, window):
        super().__init__()
        self.win = window
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        self.top = QVBoxLayout()       # what stays in sight while the page scrolls (a purse)
        outer.addLayout(self.top)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.body = QWidget()
        self.lay = QVBoxLayout(self.body)
        self.scroll.setWidget(self.body)
        outer.addWidget(self.scroll)

    @property
    def session(self):
        return self.win.session

    def tr(self, key, **params):
        return self.win.tr(key, **params)

    stale = False                      # something changed while a field of this page has the cursor: made anew when it leaves

    def typing(self):
        """The field of this page the player types into, or None."""
        w = QApplication.focusWidget()
        return w if isinstance(w, TYPING) and self.body.isAncestorOf(w) else None

    def soft(self):
        """What may change while a field has the cursor: only the words of labels (package 102, A2)."""

    def left(self):
        """The cursor left the field: what waited is made now, never between a press of the mouse and its end."""
        if not self.stale or self.typing() is not None:
            return
        if QApplication.mouseButtons() != Qt.NoButton:
            QTimer.singleShot(LATER, self, self.left)
            return
        self.refresh()

    def refresh(self):
        held = self.typing()
        if held is not None and not held.property(STRUCTURE) and not getattr(self.session, "going_back", False):
            self.stale = True
            self.soft()
            return
        self.stale = False
        at = self.scroll.verticalScrollBar().value()
        held = self.win.focusWidget()
        key = held.property(FOCUS) if held is not None else None
        self.body.setUpdatesEnabled(False)
        clear(self.lay)
        clear(self.top)
        self.build_top(self.top)
        self.build(self.lay)
        self.body.setUpdatesEnabled(True)
        QTimer.singleShot(0, self, lambda: self._back(at, key))

    def _back(self, at, key):
        self.body.layout().activate()          # the new page has its height now: before, the bar had no way to go and the page jumped up
        self.body.adjustSize()
        self.scroll.verticalScrollBar().setRange(0, max(0, self.body.sizeHint().height() - self.scroll.viewport().height(),
                                                        self.scroll.verticalScrollBar().maximum()))
        self.scroll.verticalScrollBar().setValue(at)
        if key:
            found = next((w for w in self.body.findChildren(QWidget)
                          if w.property(FOCUS) == key and w.isVisible() and w.isEnabled()), None)
            if found is not None:
                found.setFocus()

    def build(self, lay):
        raise NotImplementedError

    def build_top(self, lay):
        """The fixed head of the page, above its scroll area (nothing for most pages)."""

    def send(self, command, **params):
        """A command of this page: a refusal and the warnings of a gift stand in the message line."""
        r = self.session.dispatch(command, **params)
        if not r.ok:
            self.win.message(i18n.text_for(r, self.win.lang()))
        elif r.info.get("unmet"):
            self.win.message(gifts.unmet_text(self.tr, self.session, r.info, self.win.lang()))
        return r

    def resized(self):
        """The width of the page changed (a page with columns arranges them again)."""

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.resized()
