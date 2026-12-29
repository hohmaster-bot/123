"""What a cell of the quick panel holds (package 74): the kinds in a row, a search field, the list, "Put in the cell".
The rows come from wp/app/quick_cells.choices; .cell = the chosen {"kind", "id", "name"}. Nothing is run here."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QButtonGroup, QDialog, QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem,
                               QPushButton, QVBoxLayout)

from wp.app import quick_cells as qc
from wp.app import quick_more as qm
from wp.ui import components as cp
from wp.ui import tab_logic as tl
from wp.ui.dialog_size import SizedDialog
from wp.ui.flow_layout import FlowLayout

ID, NAME, TIP, KIND = 0, 1, 2, 3                # a row of choices
ALL = "all"                            # every kind at once
LIST = (380, 300)                      # px at 100 %: the least list


class QuickChooser(SizedDialog, QDialog):
    def __init__(self, win, session, tr, cell=None):
        super().__init__(win)
        self.win, self.session, self.tr_, self.cell, self.rows = win, session, tr, None, ()
        self.kind = (cell or {}).get("kind") or ALL
        self.setWindowTitle(tr("quick.choose_title"))
        lay, flow = QVBoxLayout(self), FlowLayout()
        self.kinds, group = {}, QButtonGroup(self)
        for k in (ALL,) + qc.KINDS:
            b = self.kinds[k] = cp.kind(QPushButton(tr("quick.kinds." + k)), cp.SEGMENT)
            b.setCheckable(True)
            b.setChecked(k == self.kind)
            b.clicked.connect(lambda _=False, k=k: self.show_kind(k))
            group.addButton(b)
            flow.addWidget(b)
        lay.addLayout(flow)
        self.search = QLineEdit()
        self.search.setPlaceholderText(tr("quick.search"))
        self.search.textChanged.connect(lambda _t: self.fill())
        lay.addWidget(self.search)
        self.list = QListWidget()
        self.list.setMinimumSize(*LIST)
        self.list.itemDoubleClicked.connect(lambda _i: self.take())
        self.list.currentRowChanged.connect(self._describe)
        lay.addWidget(self.list, 1)
        self.note = QLabel()
        self.note.setObjectName("muted")
        self.note.setWordWrap(True)
        lay.addWidget(self.note)
        bar = QHBoxLayout()
        bar.addStretch(1)
        self.ok = cp.by_key(QPushButton(tr("quick.put")), "apply", small=False)
        self.cancel = QPushButton(tr("dialog.cancel"))
        self.ok.clicked.connect(self.take)
        self.cancel.clicked.connect(self.reject)
        bar.addWidget(self.ok)
        bar.addWidget(self.cancel)
        lay.addLayout(bar)
        self.fill((cell or {}).get("id"))
        self.setup_size(win, "quick_chooser")

    def show_kind(self, kind):
        self.kind = kind
        self.kinds[kind].setChecked(True)
        self.fill()

    def fill(self, chosen=None):
        text = self.search.text()
        every = self.kind == ALL or bool(text.strip())       # package 87B B-1.11: one search over all kinds
        self.rows = (qm.everywhere(self.session, self.tr_, text, tl.skill_name) if every else
                     [r + (self.kind,) for r in qc.choices(self.session, self.tr_, self.kind, text, tl.skill_name)])
        self.list.clear()
        for row in self.rows:
            it = QListWidgetItem("%s (%s)" % (row[NAME], self.tr_("quick.kind." + row[KIND])) if every else row[NAME])
            it.setToolTip(row[TIP])
            it.setData(Qt.UserRole, row[ID])
            self.list.addItem(it)
        self.choose(chosen)
        self._describe(self.list.currentRow())

    def _describe(self, i):
        """What a press on such a cell will do."""
        if self.rows:
            text = self.tr_("quick.pick_note." + self.rows[i if 0 <= i < len(self.rows) else 0][KIND])     # clear() tells of old rows
        else:
            text = self.tr_("quick.no_macros" if self.kind == qc.MACRO and not self.search.text() else "quick.none")
        self.note.setText(text)
        cp.grey(self.ok, bool(self.rows) and i >= 0, "no_row")

    def choose(self, oid):
        """Select the row `oid`; without one the first."""
        ids = [r[ID] for r in self.rows]
        self.list.setCurrentRow(ids.index(oid) if oid in ids else 0 if ids else -1)

    def take(self):
        i = self.list.currentRow()
        if not 0 <= i < len(self.rows):
            return False
        self.cell = {"kind": self.rows[i][KIND], "id": self.rows[i][ID], "name": self.rows[i][NAME]}
        self.accept()
        return True
