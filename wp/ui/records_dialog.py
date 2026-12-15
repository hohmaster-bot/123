"""Own pools, attack records and maneuvers (package 41 P4, owner decision 1): menu Character > "Pools, attacks,
maneuvers..." (editor mode only, owner decision 2). A list per kind with Add (add_pool / add_attack / add_maneuver,
then the generic form of the new record), Edit (the generic form, D40) and Remove (remove_pool / remove_attack /
remove_maneuver): every change a command (journal, undo). Stances are feats (the Feats tab form: "stance").
"""
from PySide6.QtWidgets import QComboBox, QDialog, QHBoxLayout, QLabel, QListWidget, QPushButton, QVBoxLayout

from wp.i18n import i18n
from wp.ui import components as cp
from wp.ui.dialog_size import SizedDialog
from wp.ui.form_dialog import open_form

KINDS = ("pools", "attacks", "maneuvers")
KEY = {"pools": "pid", "attacks": "rid", "maneuvers": "mid"}
REMOVE = {"pools": ("remove_pool", "pid"), "attacks": ("remove_attack", "rid"), "maneuvers": ("remove_maneuver", "mid")}
UNARMED, UNARMED_GROUP = "unarmed", "unarmed_combat"     # the new attack record starts unarmed (then its form)


class RecordsDialog(SizedDialog, QDialog):
    def __init__(self, win):
        super().__init__(win)
        self.win, self.session = win, win.session
        tr = win.tr
        lay = QVBoxLayout(self)
        self.kind = QComboBox()
        for k in KINDS:
            self.kind.addItem(tr("records_dialog.kind." + k), k)
        self.kind.currentIndexChanged.connect(lambda _=0: self.reload())
        lay.addWidget(self.kind)
        self.list = QListWidget()
        lay.addWidget(self.list, 1)
        bar = QHBoxLayout()
        self.buttons = {}
        for key in ("add", "edit", "remove"):
            b = cp.by_key(QPushButton(tr("records_dialog." + key)), key, small=False)
            b.clicked.connect(lambda _=False, k=key: self.act(k))
            self.buttons[key] = b
            bar.addWidget(b)
        bar.addStretch(1)
        lay.addLayout(bar)
        self.message = QLabel()
        self.message.setObjectName("message")
        self.message.setWordWrap(True)
        lay.addWidget(self.message)
        self.ids = []
        self.setWindowTitle(tr("records_dialog.title"))
        self.reload()
        self.setup_size(win, "records")

    def current(self):
        return self.kind.currentData() or KINDS[0]

    def reload(self):
        kind = self.current()
        recs = getattr(self.session.character, kind)
        self.ids = [getattr(r, KEY[kind]) for r in recs]
        self.list.clear()
        for r in recs:
            self.list.addItem(getattr(r, "name", "") or getattr(r, KEY[kind]))

    def select(self, oid):
        if oid in self.ids:
            self.list.setCurrentRow(self.ids.index(oid))

    def selected(self):
        r = self.list.currentRow()
        return self.ids[r] if 0 <= r < len(self.ids) else None

    def _run(self, command, **params):
        r = self.session.dispatch(command, **params)
        cp.say(self.message, "" if r.ok else i18n.text_for(r, self.win.lang()), cp.ERROR)
        self.reload()
        return r

    def act(self, key):
        kind, tr = self.current(), self.win.tr
        if key == "add":
            if kind == "pools":
                r = self._run("add_pool", name=tr("records_dialog.new_pool"))
            elif kind == "attacks":
                r = self._run("add_attack", iid=UNARMED, group=UNARMED_GROUP)
            else:
                r = self._run("add_maneuver", name=tr("records_dialog.new_maneuver"))
            if not r.ok:
                return r
            oid = self.ids[-1]
            self.select(oid)
            return open_form(self.win, kind, oid, title=tr("tabs_page.edit_record"))
        oid = self.selected()
        if oid is None:
            return None
        if key == "edit":
            return open_form(self.win, kind, oid, title=tr("tabs_page.edit_record"))
        cmd, param = REMOVE[kind]
        return self._run(cmd, **{param: oid})


def open_records(win):
    if not getattr(win.session, "editor_mode", False) or win.session.character is None:
        return None
    dlg = RecordsDialog(win)
    win.records_dialog = dlg
    if not win.quiet:
        dlg.open()
    return dlg
