"""The section "Lite" of the settings (package 75 D): the opacity of the plates, the scale of Lite, the global keys, the pages
(what each shows, its key; add, remove), "Put the panels back". The mode switch stands here too.

Everything is the active lite layout profile (wp/settings/lite.py: lite_page_*, lite_place_reset, profile_set) or the app
setting "hotkeys" (the key that switches the modes). Under a key: what is wrong with it (another program holds it; a bare
letter could not be typed anywhere else). While a key is being chosen the global keys are off, or F2 would switch the page."""
from PySide6.QtCore import Signal
from PySide6.QtGui import QKeySequence
from PySide6.QtWidgets import (QComboBox, QFormLayout, QGridLayout, QKeySequenceEdit, QLabel, QLineEdit, QPushButton, QSpinBox,
                               QVBoxLayout, QWidget)

from wp.app import ui_data
from wp.app import lite_data as ls
from wp.theme import contrast as ct
from wp.theme import themes
from wp.ui import components as cp
from wp.ui import lite_mode
from wp.ui import overlay_win as ow

PERCENT = " %"
KIND, KEY, REMOVE = range(3)
KEYS = (lite_mode.TOGGLE,) + ls.KEYS
META = (("Meta", "Win"), ("Return", "Enter"), ("PgUp", "PageUp"), ("PgDown", "PageDown"), ("Ins", "Insert"), ("Del", "Delete"))


def to_text(seq):
    """A Qt key sequence in the words of the settings ("Ctrl+Alt+H"); "" = no key."""
    parts = seq.toString(QKeySequence.PortableText).split("+")
    return "+".join(dict(META).get(p, p) for p in parts if p)


def to_qt(text):
    back = {b: a for a, b in META}
    return QKeySequence("+".join(back.get(p, p) for p in str(text or "").split("+")))


class KeyEdit(QKeySequenceEdit):
    """One key; chosen(text) when it is typed or cleared."""
    chosen, busy = Signal(str), Signal(bool)

    def __init__(self):
        super().__init__()
        self.setMaximumSequenceLength(1)
        self.setClearButtonEnabled(True)
        self.shown = ""
        self.editingFinished.connect(self.done)
        self.keySequenceChanged.connect(lambda seq: self.done() if seq.isEmpty() else None)

    def show_key(self, text, empty):
        self.shown = text
        self.setKeySequence(to_qt(text))
        self.findChild(QLineEdit).setPlaceholderText(empty)     # Qt writes its own English words there

    def done(self):
        text = to_text(self.keySequence())
        if text != self.shown:
            self.shown = text
            self.chosen.emit(text)

    def focusInEvent(self, event):
        self.busy.emit(True)
        super().focusInEvent(event)

    def focusOutEvent(self, event):
        super().focusOutEvent(event)
        self.busy.emit(False)


class LiteBox(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win, self.session, self._tr, self._busy = win, None, None, False
        self.mode = lite_mode.of(win)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.enter = self._button(self.mode.enter)
        lay.addWidget(self.enter)
        form = QFormLayout()
        form.setRowWrapPolicy(QFormLayout.WrapLongRows)
        lay.addLayout(form)
        self.names, self.opacity, self.scale = {}, self._spin("opacity"), self._spin("scale")
        self.pale = self._line("warning")
        for name, w in (("opacity", self.opacity), ("scale", self.scale)):
            self.names[name] = QLabel()
            form.addRow(self.names[name], w)
        lay.addWidget(self.pale)
        self.names["keys"] = self._line("block_title")
        lay.addWidget(self.names["keys"])
        grid = QGridLayout()
        lay.addLayout(grid)
        self.keys, self.key_names, self.notes = {}, {}, {}
        for i, action in enumerate(KEYS):
            self.key_names[action], self.keys[action], self.notes[action] = QLabel(), self._key(), self._line("warning")
            self.key_names[action].setWordWrap(True)
            self.keys[action].chosen.connect(lambda text, a=action: self.set_key(a, text))
            grid.addWidget(self.key_names[action], i + i, KIND)
            grid.addWidget(self.keys[action], i + i, KEY)
            grid.addWidget(self.notes[action], i + i + 1, KIND, 1, REMOVE)
        self.names["pages"] = self._line("block_title")
        lay.addWidget(self.names["pages"])
        self.page_grid = QGridLayout()
        lay.addLayout(self.page_grid)
        self.pages = {}
        self.add, self.reset = self._button(self.add_page), self._button(lambda: self.run("lite_place_reset"))
        self.move_note = self._line("muted")
        for w in (self.add, self.move_note, self.reset):
            lay.addWidget(w)

    # ------------------------------------------------------------ widgets
    def _line(self, name):
        lab = QLabel()
        lab.setObjectName(name)
        lab.setWordWrap(True)
        return lab

    def _button(self, fn):
        b = QPushButton()
        b.setObjectName("small")
        b.clicked.connect(lambda _=False: fn())
        return b

    def _spin(self, field):
        s = QSpinBox()
        s.setRange(*ui_data.profile_field_range(ls.MODE, field))
        s.setSuffix(PERCENT)
        s.editingFinished.connect(lambda: None if self._busy else self.set_field(field, int(s.value())))
        return s

    def _key(self):
        k = KeyEdit()
        k.busy.connect(self.mode.pause)
        return k

    # ------------------------------------------------------------ commands (settings only)
    def run(self, command, **params):
        r = self.win.session_settings(command, **params)
        if not r.ok:
            self._show()                   # a refused value goes back to the saved one
        return r

    def profile(self):
        return self.session.profile(ls.MODE)

    def set_field(self, field, value):
        if value == (self.now_opacity() if field == "opacity" else self.profile().get(field)):
            return None
        return self.run("profile_set", mode=ls.MODE, pid=self.profile()["id"], **{field: value})

    def set_key(self, action, text):
        if action == lite_mode.TOGGLE:
            return self.run("settings_set", key="hotkeys", value=dict(self.session.setting("hotkeys"), **{action: text}))
        return self.run("profile_set", mode=ls.MODE, pid=self.profile()["id"], **{action: text})

    def add_page(self):
        """A page of a kind that is not there yet; its key is chosen after that."""
        have = {p["kind"] for p in self.profile()["pages"]}
        return self.run("lite_page_add", kind=next((k for k in ls.KINDS if k not in have), ls.KINDS[0]))

    # ------------------------------------------------------------ show
    def now_opacity(self):
        return int(self.profile().get("opacity") or self.win.theme()["overlay_opacity"])

    def note(self, key):
        """What is wrong with a key."""
        if not key:
            return ""
        if not self.mode.hotkeys.probe(key):
            return self._tr("lite.set.taken")
        return self._tr("lite.set.plain") if ow.plain(key) else ""

    def _rows(self):
        """One row per page: what it shows, its key, "Remove"; a line under it when the key is bad."""
        pages = self.profile()["pages"]
        if tuple(self.pages) != tuple(p["id"] for p in pages):
            for row in self.pages.values():
                for w in row.values():
                    w.hide()
                    self.page_grid.removeWidget(w)
                    w.deleteLater()
            self.pages = {}
            for i, p in enumerate(pages):
                row = self.pages[p["id"]] = {"kind": QComboBox(), "key": self._key(), "remove": QPushButton(),
                                             "note": self._line("warning")}
                cp.by_key(row["remove"], "remove")
                for kind in ls.KINDS:
                    row["kind"].addItem("", kind)
                row["kind"].activated.connect(lambda i, pid=p["id"], c=row["kind"]: self.run("lite_page_set", pid=pid,
                                                                                           kind=c.itemData(i)))
                row["key"].chosen.connect(lambda text, pid=p["id"]: self.run("lite_page_set", pid=pid, key=text))
                row["remove"].clicked.connect(lambda _=False, pid=p["id"]: self.run("lite_page_remove", pid=pid))
                for col, name in ((KIND, "kind"), (KEY, "key"), (REMOVE, "remove")):
                    self.page_grid.addWidget(row[name], i + i, col)
                self.page_grid.addWidget(row["note"], i + i + 1, KIND, 1, REMOVE + 1)
        for p in pages:
            row = self.pages[p["id"]]
            for i in range(row["kind"].count()):
                row["kind"].setItemText(i, self._tr("tab." + row["kind"].itemData(i)))
            row["kind"].setCurrentIndex(row["kind"].findData(p["kind"]))
            row["key"].show_key(p.get("key", ""), self._tr("lite.set.no_key"))
            row["remove"].setText(self._tr("lite.set.remove"))
            row["remove"].setEnabled(len(pages) > 1)
            self._note(row["note"], self.note(p.get("key", "")))

    def _note(self, lab, text):
        lab.setText(text)
        lab.setVisible(bool(text))

    def retranslate(self, tr):
        self._tr = tr
        for name, lab in self.names.items():
            lab.setText(tr("lite.set." + name))
        for action, lab in self.key_names.items():
            lab.setText(tr("lite.key." + action))
        for name, w in (("enter", self.enter), ("add", self.add), ("reset", self.reset), ("move_note", self.move_note),
                        ("pale", self.pale)):
            w.setText(tr("lite.set." + name))
        self._show()

    def refresh(self, session):
        self.session = session
        self._show()

    def _show(self):
        if self._tr is None or self.session is None:
            return
        prof, self._busy = self.profile(), True
        try:
            self.opacity.setValue(self.now_opacity())
            self.scale.setValue(int(prof["scale"]))
            worst, _all = ct.overlay_contrast(dict(self.win.theme(), overlay_opacity=self.now_opacity()))
            self.pale.setVisible(worst < ct.limit_of("caption", themes.SCHEMA))
            for action, edit in self.keys.items():
                key = self.session.setting("hotkeys").get(action, "") if action == lite_mode.TOGGLE else prof.get(action, "")
                edit.show_key(key, self._tr("lite.set.no_key"))
                self._note(self.notes[action], self.note(key))
            self._rows()
            self.enter.setEnabled(not self.mode.on and self.session.character is not None)
            self.reset.setEnabled(bool(prof.get("plates")))
        finally:
            self._busy = False
