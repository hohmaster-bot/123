"""Own pools, attack records and maneuvers (package 41 P4, owner decision 1): menu Character > "Pools, attacks,
maneuvers..." (editor mode only, owner decision 2). A list per kind with Add (add_pool / add_attack / add_maneuver,
then the generic form of the new record), Edit (the generic form, D40) and Remove (remove_pool / remove_attack /
remove_maneuver): every change a command (journal, undo). Stances are feats (the Feats tab form: "stance").
"""
from PySide6.QtWidgets import (QCheckBox, QDialog, QHBoxLayout, QLabel, QListWidget, QPushButton, QSpinBox,
                               QVBoxLayout)

from wp.app import attack_rows as ar
from wp.app import mastery_data as md
from wp.i18n import i18n
from wp.ui import components as cp
from wp.ui import popups
from wp.ui.special_dialog import open_special
from wp.ui.dialog_size import SizedDialog
from wp.ui.dialogs import _Base
from wp.ui.form_dialog import open_form

KINDS = ("pools", "attacks", "maneuvers", "weapons")     # weapons (package 78): mastery, free in the sheet editor
KEY = {"pools": "pid", "attacks": "rid", "maneuvers": "mid"}
REMOVE = {"pools": ("remove_pool", "pid"), "attacks": ("remove_attack", "rid"), "maneuvers": ("remove_maneuver", "mid")}
UNARMED = ar.UNARMED


class RecordsDialog(SizedDialog, QDialog):
    def __init__(self, win):
        super().__init__(win)
        self.win, self.session = win, win.session
        tr = win.tr
        lay = QVBoxLayout(self)
        self.kind = popups.Combo()
        for k in KINDS:
            self.kind.addItem(tr("records_dialog.kind." + k), k)
        self.kind.currentIndexChanged.connect(lambda _=0: self.reload())
        lay.addWidget(self.kind)
        self.weapon = popups.Combo()                 # package 77: the thing of a new attack record (shown for the attacks)
        self.weapon.setToolTip(tr("records_dialog.weapon"))
        self.weapon.setAccessibleName(tr("records_dialog.weapon"))
        lay.addWidget(self.weapon)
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
        if kind == "weapons":
            return self.reload_mastery()
        recs = getattr(self.session.character, kind)
        self.ids = [getattr(r, KEY[kind]) for r in recs]
        self.fill_weapons(kind)
        self.list.clear()
        for r in recs:
            self.list.addItem(getattr(r, "name", "") or (ar.record_text(self.session, r, self.win.tr("attack.unarmed")) if kind == "attacks" else "") or getattr(r, KEY[kind]))

    def reload_mastery(self):
        """The nodes of the sheet with their level; Add: a group of the catalog or a named weapon not yet there."""
        rows = md.rows(self.session)
        self.ids = [r[0] for r in rows]
        self.weapon.setVisible(True)
        self.weapon.setToolTip(self.win.tr("records_dialog.mastery_add"))
        self.weapon.clear()
        for wid in md.targets(self.session):
            if wid not in self.ids:
                self.weapon.addItem(md.label(self.session, wid), wid)
        self.list.clear()
        for _wid, name, _level, level_text, _price, _free, _opened in rows:
            self.list.addItem(self.win.tr("records_dialog.mastery_row", name=name, level=level_text))
        return None

    def act_mastery(self, key):
        if key == "add":
            wid = self.weapon.currentData()
            if not wid:
                return None
            r = self._run("set_mastery", **md.node_params(self.session, wid))
            if r.ok:
                self.select(wid)
            return r
        oid = self.selected()
        if oid is None:
            return None
        if key == "remove":
            return self._run("remove_mastery", wid=oid)
        return self.edit_mastery(oid)

    def edit_mastery(self, wid):
        dlg = MasteryEdit(self, wid, *md.node_state(self.session, wid))
        self.mastery_edit = dlg
        if not self.win.quiet:
            dlg.open()
        return dlg

    def fill_weapons(self, kind):
        """What a new attack can be made with: unarmed and every weapon or shield of the character."""
        self.weapon.setVisible(kind == "attacks")
        self.weapon.setToolTip(self.win.tr("records_dialog.weapon"))
        if kind != "attacks":
            return
        now = self.weapon.currentData()
        self.weapon.clear()
        self.weapon.addItem(self.win.tr("attack.unarmed"), UNARMED)
        for iid, name in ar.weapons(self.session):
            self.weapon.addItem(name, iid)
        self.weapon.setCurrentIndex(max(0, self.weapon.findData(now)))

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

    def _of_group(self, mid):
        """A maneuver a weapon group brings is changed in the group; here only the player's own parts."""
        return any(m.mid == mid and m.source.startswith("group:") for m in self.session.character.maneuvers)

    def act(self, key):
        kind, tr = self.current(), self.win.tr
        if kind == "weapons":
            return self.act_mastery(key)
        if key == "add":
            if kind == "pools":
                r = self._run("add_pool", name=tr("records_dialog.new_pool"))
            elif kind == "attacks":
                r = self._run("add_attack", **ar.new_record(self.session, self.weapon.currentData() or UNARMED))
            else:                          # package 83 C4: the window of a special attack
                return open_special(self.win, done=self.reload)
            if not r.ok:
                return r
            oid = self.ids[-1]
            self.select(oid)
            return open_form(self.win, kind, oid, title=tr("tabs_page.edit_record"))
        oid = self.selected()
        if oid is None:
            return None
        if key == "edit":
            if kind == "maneuvers" and not self._of_group(oid):
                return open_special(self.win, oid, done=self.reload)
            return open_form(self.win, kind, oid, title=tr("tabs_page.edit_record"))
        cmd, param = REMOVE[kind]
        return self._run(cmd, **{param: oid})


class MasteryEdit(_Base):
    """The bought grades and the combat basics of one node, free (the sheet editor)."""

    def __init__(self, records, wid, grades, basics, top):
        tr = records.win.tr
        super().__init__(records, tr("mastery.edit", name=md.group_name(records.session, wid)), tr)
        self.records, self.wid = records, wid
        self.grades = QSpinBox()
        self.grades.setRange(0, top)
        self.grades.setValue(int(grades))
        self.form.addRow(tr("mastery.edit_grades"), self.grades)
        self.basics = QCheckBox(tr("mastery.edit_basics"))
        self.basics.setChecked(bool(basics))
        self.form.addRow(self.basics)
        self.accepted.connect(self._save)
        self.setup_size(records.win, "mastery_edit")

    def _save(self):
        r = self.records._run("set_mastery", grades=self.grades.value(), basics=self.basics.isChecked(),
                              **md.node_params(self.records.session, self.wid))
        self.records.select(self.wid)
        return r


def open_records(win):
    if not getattr(win.session, "editor_mode", False) or win.session.character is None:
        return None
    dlg = RecordsDialog(win)
    win.records_dialog = dlg
    if not win.quiet:
        dlg.open()
    return dlg
