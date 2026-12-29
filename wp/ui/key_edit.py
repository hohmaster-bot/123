"""Choosing a key (packages 75 D, 76 A): KeyEdit = the field that takes the next pressed key or combination; KeyRow = an action
of the key table with its key, "Change", "Default", "Remove" and a line with what is wrong with the key.

Never refused (owner): a key that another program or another action has is only named. While the field waits for a key all the
global keys are off (busy), or F2 would switch the page."""
from PySide6.QtCore import QObject, Signal
from PySide6.QtGui import QKeySequence
from PySide6.QtWidgets import QKeySequenceEdit, QLabel, QLineEdit, QPushButton

from wp.app import key_table as kt
from wp.ui import components as cp
from wp.ui import lite_mode
from wp.ui import overlay_win as ow

META = (("Meta", "Win"), ("Return", "Enter"), ("PgUp", "PageUp"), ("PgDown", "PageDown"), ("Ins", "Insert"), ("Del", "Delete"))
BUTTONS = ("change", "reset", "clear")
COLUMNS = range(2 + len(BUTTONS))
SPACE = " "


def to_text(seq):
    """A Qt key sequence in the words of the settings ("Ctrl+Alt+H"); "" = no key."""
    parts = seq.toString(QKeySequence.PortableText).split("+")
    return "+".join(dict(META).get(p, p) for p in parts if p)


def to_qt(text):
    back = {b: a for a, b in META}
    return QKeySequence("+".join(back.get(p, p) for p in str(text or "").split("+")))


class KeyEdit(QKeySequenceEdit):
    """Waits for one key; chosen(text) when it is typed."""
    chosen, busy = Signal(str), Signal(bool)

    def __init__(self):
        super().__init__()
        self.setMaximumSequenceLength(1)
        self.waits = False
        self.editingFinished.connect(self.done)

    def wait(self, words):
        self.clear()
        self.waits = True
        self.findChild(QLineEdit).setPlaceholderText(words)     # Qt writes its own English words there
        self.show()
        self.setFocus()

    def done(self):
        text = to_text(self.keySequence())
        if text and self.waits:            # losing the focus says "finished" once more
            self.waits = False
            self.chosen.emit(text)

    def focusInEvent(self, event):
        self.busy.emit(True)
        super().focusInEvent(event)

    def focusOutEvent(self, event):
        super().focusOutEvent(event)
        self.busy.emit(False)


class KeyRow(QObject):
    """The widgets of one action; put(grid, row) places them in two lines of a grid."""

    def __init__(self, win, action):
        super().__init__(win)
        self.win, self.action, self.mode, self.tr = win, action, lite_mode.of(win), win.tr
        self.name, self.key, self.note, self.edit = QLabel(), QLabel(), QLabel(), KeyEdit()
        self.name.setWordWrap(True)
        self.key.setObjectName("value")
        self.note.setObjectName("warning")
        self.note.setWordWrap(True)
        self.buttons = {k: cp.by_key(QPushButton(), k) for k in BUTTONS}
        for k, b in self.buttons.items():
            b.clicked.connect(lambda _=False, k=k: getattr(self, k)())
        self.edit.busy.connect(self.waiting)
        self.edit.chosen.connect(self.choose)
        self.edit.hide()

    def put(self, grid, row):
        name, key, *rest = COLUMNS
        for w, column in ((self.name, name), (self.key, key), (self.edit, key)):
            grid.addWidget(w, row + row, column)
        for b, column in zip(self.buttons.values(), rest):
            grid.addWidget(b, row + row, column)
        grid.addWidget(self.note, row + row + 1, name, 1, len(COLUMNS))
        self.edit.hide()
        self.note.hide()

    def widgets(self):
        return (self.name, self.key, self.edit, self.note) + tuple(self.buttons.values())

    # ------------------------------------------------------------ the buttons
    def change(self):
        """The next key (or combination) becomes the key of the action."""
        self.key.hide()
        self.edit.wait(self.tr("keys.press"))

    def waiting(self, on):
        self.mode.pause(on)
        if not on:
            self.edit.hide()
            self.key.show()

    def choose(self, text):
        r = self.win.session_settings("key_set", action=self.action, key=text)
        self.edit.clearFocus()
        self.waiting(False)
        return r

    def reset(self):
        return self.win.session_settings("key_reset", action=self.action)

    def clear(self):
        return self.win.session_settings("key_set", action=self.action, key="")

    # ------------------------------------------------------------ show
    def problems(self, key):
        """Another action has the key, another program holds it, a bare letter could not be typed anywhere else."""
        s, tr, out = self.win.session, self.tr, []
        double = kt.double(s, self.action)
        if double is not None:
            other, wins = double
            out.append(tr("keys.double" if wins else "keys.double_first", name=kt.name(s, tr, other)))
        if key and self.action not in kt.FULL_KEYS:
            if not self.mode.hotkeys.probe(key):
                out.append(tr("keys.taken"))
            if ow.plain(key):
                out.append(tr("keys.plain"))
            signs = self.mode.hotkeys.types(key)
            if signs:
                out.append(tr("keys.altgr", signs=signs))
        return SPACE.join(out)

    def show_state(self):
        s, tr = self.win.session, self.win.tr
        self.tr, key = tr, kt.key_of(s, self.action)
        self.name.setText(kt.name(s, tr, self.action))
        self.key.setText(key or tr("keys.none"))
        for k, b in self.buttons.items():
            b.setText(tr("keys.button." + k))
        self.buttons["reset"].setToolTip(tr("keys.default", keys=kt.default_of(self.action) or tr("keys.none")))
        cp.grey(self.buttons["reset"], kt.changed(s, self.action), "default_key")
        cp.grey(self.buttons["clear"], bool(key), "no_key")
        text = self.problems(key)
        self.note.setText(text)
        self.note.setVisible(bool(text))
