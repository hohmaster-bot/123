"""The section "Lite" of the settings (packages 75 D, 76 B): the mode switch, the opacity of the plates, the scale of Lite, its
pages with their keys, "Page editor...", "Put the panels back".

The opacity, the scale, the pages and the places are the active lite layout profile (wp/settings/lite.py), the keys are the ones
of the program (wp/settings/keys.py); the whole table of keys: the section "Keys" (keys_box.py)."""
from PySide6.QtWidgets import QFormLayout, QGridLayout, QLabel, QPushButton, QSpinBox, QVBoxLayout, QWidget

from wp.app import key_table as kt
from wp.app import lite_data as ld
from wp.app import ui_data
from wp.theme import contrast as ct
from wp.theme import themes
from wp.ui import lite_mode
from wp.ui.key_edit import KeyRow
from wp.ui.keys_box import fill
from wp.ui.lite_window import PERCENT as FULL_SCALE

PERCENT = " %"
KEYS = "keys"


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
        self.names["pages"] = self._line("block_title")
        lay.addWidget(self.names["pages"])
        self.page_grid, self.pages = QGridLayout(), {}
        lay.addLayout(self.page_grid)
        self.edit = self._button(self.mode.editor_pages)
        self.all_keys = self._button(lambda: self.mode.settings(KEYS))
        self.reset = self._button(lambda: self.run("lite_place_reset"))
        self.move_note = self._line("muted")
        for w in (self.edit, self.all_keys, self.move_note, self.reset):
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
        s.setRange(*ui_data.profile_field_range(ld.MODE, field))
        s.setSuffix(PERCENT)
        s.editingFinished.connect(lambda: None if self._busy else self.set_field(field, int(s.value())))
        return s

    # ------------------------------------------------------------ commands (settings only)
    def run(self, command, **params):
        r = self.win.session_settings(command, **params)
        if not r.ok:
            self._show()                   # a refused value goes back to the saved one
        return r

    def profile(self):
        return self.session.profile(ld.MODE)

    def set_field(self, field, value):
        if value == (self.now_opacity() if field == "opacity" else self.profile().get(field)):
            return None
        return self.run("profile_set", mode=ld.MODE, pid=self.profile()["id"], **{field: value})

    # ------------------------------------------------------------ show
    def now_opacity(self):
        return int(self.profile().get("opacity") or self.win.theme()["overlay_opacity"])

    def _rows(self):
        """A row per page: its name, its key."""
        want = tuple(p["id"] for p in ld.pages(self.session))
        if tuple(self.pages) != want:
            old, self.pages = self.pages, {i: self.pages.get(i) or KeyRow(self.win, kt.PAGE + i) for i in want}
            fill(self.page_grid, list(self.pages.values()))
            for i in [i for i in old if i not in self.pages]:
                old[i].deleteLater()
        for row in self.pages.values():
            row.show_state()

    def retranslate(self, tr):
        self._tr = tr
        for name, lab in self.names.items():
            lab.setText(tr("lite.set." + name))
        for name, w in (("enter", self.enter), ("edit", self.edit), ("all_keys", self.all_keys), ("reset", self.reset),
                        ("move_note", self.move_note), ("pale", self.pale)):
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
            self.scale.setValue(int(prof.get("scale", FULL_SCALE)))
            worst, _all = ct.overlay_contrast(dict(self.win.theme(), overlay_opacity=self.now_opacity()))
            self.pale.setVisible(worst < ct.limit_of("caption", themes.SCHEMA))
            self._rows()
            self.enter.setEnabled(not self.mode.on and self.session.character is not None)
            self.reset.setEnabled(bool(prof.get("plates")))
        finally:
            self._busy = False
