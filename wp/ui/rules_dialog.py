"""The rule constants list editor (package 41 P4, owner decision 1): Settings window > "Rule constants..." (editor mode
only, owner decision 2). A search line, the table of every rule setting of the character (name, id, default, value,
changed) and under it the value field with Set (set_rule_setting) and Reset (reset_rule_setting): journal, undo. The
Qt-free part is wp/app/rule_constants.py; a bad value shows its message and nothing is saved.
"""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QDialog, QHBoxLayout, QLabel, QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
                               QVBoxLayout)

from wp.app import forms
from wp.app import rule_constants as rc
from wp.i18n import i18n
from wp.ui import components as cp
from wp.ui.dialog_size import SizedDialog
from wp.ui.form_dialog import label_of
from wp.ui.flow_layout import fit_columns

COLS = ("name", "id", "default", "value", "changed")


def shown(v):
    """A number / text as it is; a list or a table as its data text."""
    return v if isinstance(v, (int, float, str)) else forms.text(forms.Field("", forms.ANY, v, None, None, None, False))


class RulesDialog(SizedDialog, QDialog):
    def __init__(self, win):
        super().__init__(win)
        self.win, self.session = win, win.session
        tr = win.tr
        lay = QVBoxLayout(self)
        self.search = QLineEdit()
        self.search.setPlaceholderText(tr("rules_dialog.search"))
        self.search.textChanged.connect(lambda _t: self.reload())
        lay.addWidget(self.search)
        self.table = QTableWidget(0, len(COLS))
        self.table.setHorizontalHeaderLabels([tr("rules_dialog.col." + c) for c in COLS])
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.itemSelectionChanged.connect(self._picked)
        lay.addWidget(self.table, 1)
        bar = QHBoxLayout()
        self.value = QLineEdit()
        self.set_button, self.reset_button = QPushButton(tr("rules_dialog.set")), QPushButton(tr("rules_dialog.reset"))
        cp.by_key(self.set_button, "set_button", small=False)
        cp.by_key(self.reset_button, "reset", small=False)
        self.set_button.clicked.connect(self.set_value)
        self.reset_button.clicked.connect(self.reset)
        bar.addWidget(self.value, 1)
        bar.addWidget(self.set_button)
        bar.addWidget(self.reset_button)
        lay.addLayout(bar)
        self.message = QLabel()
        self.message.setObjectName("message")
        self.message.setWordWrap(True)
        lay.addWidget(self.message)
        self.rows = []
        self.setWindowTitle(tr("rules_dialog.title"))
        self.reload()
        self.setup_size(win, "rules")

    def reload(self):
        keep = self.selected()
        self.rows = list(rc.rows(self.session, self.search.text(), self.win.tr))
        self.table.setRowCount(len(self.rows))
        for i, (key, label, value, default, changed, _t) in enumerate(self.rows):
            for c, text in enumerate((label, key, shown(default), shown(value),
                                      self.win.tr("tabs_page.yes") if changed else "")):
                it = QTableWidgetItem(str(text))
                it.setFlags(it.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(i, c, it)
        fit_columns(self.table)
        if keep is not None:
            self.pick(keep)

    def selected(self):
        r = self.table.currentRow()
        return self.rows[r][0] if 0 <= r < len(self.rows) else None

    def pick(self, key):
        keys = [r[0] for r in self.rows]
        if key in keys:
            self.table.selectRow(keys.index(key))

    def _picked(self):
        key = self.selected()
        self.value.setText(forms.text(rc.field(self.session, key)) if key else "")

    def _result(self, r):
        if not r.ok:
            cp.say(self.message, i18n.text_for(r, self.win.lang()), cp.ERROR)
            return r
        cp.say(self.message, "")
        self.reload()
        return r

    def set_value(self):
        key = self.selected()
        if key is None:
            return None
        try:
            return self._result(rc.set_value(self.session, key, self.value.text()))
        except forms.FormError as e:
            vals = list(e.values)
            vals[0] = next((r[1] for r in self.rows if r[0] == key), label_of(self.win.tr, vals[0]))
            cp.say(self.message, self.win.tr(e.key, values=tuple(vals)), cp.ERROR)
            return None

    def reset(self):
        key = self.selected()
        return None if key is None else self._result(rc.reset(self.session, key))


def open_rules(win):
    if not getattr(win.session, "editor_mode", False) or win.session.character is None:
        return None
    dlg = RulesDialog(win)
    win.rules_dialog = dlg
    if not win.quiet:
        dlg.open()
    return dlg
