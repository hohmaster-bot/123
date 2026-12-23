"""The section "Keys" of the settings (package 76 A, owner: "a combination or just one key that always triggers what the player
needs"): one table of every action a key starts, by groups: the modes, the pages of Lite, the cells of the quick access panel,
the full window (wp/app/key_table.py). The keys are the same for all characters. A row: wp/ui/key_edit.py."""
from PySide6.QtWidgets import QGridLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from wp.app import key_table as kt
from wp.ui.key_edit import KeyRow


def fill(grid, rows):
    """The rows one under another; the old ones go."""
    while grid.count():
        w = grid.takeAt(0).widget()
        if w is not None and all(w not in r.widgets() for r in rows):
            w.hide()
            w.deleteLater()
    for i, r in enumerate(rows):
        r.put(grid, i)


class KeysBox(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win, self._tr, self.rows, self.grids, self.titles = win, None, {}, {}, {}
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.note = QLabel()
        self.note.setObjectName("muted")
        self.note.setWordWrap(True)
        lay.addWidget(self.note)
        for group in kt.GROUPS:
            self.titles[group] = QLabel()
            self.titles[group].setObjectName("block_title")
            self.titles[group].setWordWrap(True)
            lay.addWidget(self.titles[group])
            self.grids[group] = QGridLayout()
            lay.addLayout(self.grids[group])
        self.newer = QVBoxLayout()     # package 83 A7: keys of a newer version, only removable
        lay.addLayout(self.newer)
        self.menus = QPushButton()     # package 79: the menus themselves are in "Quick access"
        self.menus.setObjectName("small")
        self.menus.clicked.connect(lambda _=False: self.win.lite_mode.settings("quick"))
        lay.addWidget(self.menus)
        self.all = QPushButton()
        self.all.setObjectName("small")
        self.all.clicked.connect(lambda _=False: self.win.session_settings("keys_reset"))
        lay.addWidget(self.all)

    def _build(self, actions):
        """New rows only for the actions that came or went (a page, a larger panel)."""
        if tuple(self.rows) == actions:
            return
        old, self.rows = self.rows, {a: self.rows.get(a) or KeyRow(self.win, a) for a in actions}
        for group in kt.GROUPS:
            fill(self.grids[group], [r for a, r in self.rows.items() if kt.group_of(a) == group])
        for a in [a for a in old if a not in self.rows]:
            old[a].deleteLater()

    def retranslate(self, tr):
        self._tr = tr
        self._show()

    def refresh(self, _session):
        self._show()

    def _show(self):
        if self._tr is None:
            return
        self.note.setText(self._tr("keys.note"))
        for group, lab in self.titles.items():
            lab.setText(self._tr("keys.group." + group))
        self.menus.setText(self._tr("keys.menus_button"))
        self.all.setText(self._tr("keys.reset_all"))
        self._build(kt.actions(self.win.session))
        for r in self.rows.values():
            r.show_state()
        self._show_newer()

    def _show_newer(self):
        while self.newer.count():
            w = self.newer.takeAt(0).widget()
            if w is not None:
                w.hide()
                w.deleteLater()
        self.unknown = {}
        for action, key in kt.unknown(self.win.session):
            b = QPushButton(self._tr("keys.unknown_remove", action=action, shortcut=key or self._tr("keys.none")))
            b.setObjectName("small")
            b.clicked.connect(lambda _=False, a=action: self.win.session_settings("key_reset", action=a))
            self.newer.addWidget(b)
            self.unknown[action] = b
