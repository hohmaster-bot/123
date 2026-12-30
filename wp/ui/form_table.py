"""The list / table widget of the generic form dialog (package 42 P1, D40): the rows of a table field of the Qt-free
form model (wp/app/form_tables.py). One column per row field: a list to choose from for an enum / reference column,
a text cell for the others; "+" adds a row with the defaults of the row record, "-" removes the selected row. The
typed texts go back to the form model, which checks every cell (a bad cell: nothing is saved).
"""
from PySide6.QtCore import Signal
from PySide6.QtWidgets import (QComboBox, QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem, QVBoxLayout,
                               QWidget)

from wp.app import form_picks, form_tables, forms
from wp.ui import components as cp
from wp.ui import popups
from wp.ui.ns_button import Word
from wp.ui.form_picks import number_box


YES_NO = (("", "journal.no"), ("1", "journal.yes"))     # the stored texts of a yes / no cell (wp/app/forms.py)


COLUMN_MIN, COLUMN_MAX = 72, 170        # px
ROWS_SHOWN = 5                         # so many rows are seen without scrolling


class TableField(QWidget):
    changed = Signal()                 # a row added / removed or a cell changed (the purchase dialog re-runs its offer)

    def __init__(self, field, label, tr, texts=None, word=None):
        super().__init__()
        self.texts = texts or {}           # {column: {value: shown text}} (package 42 P3: skill / spell names)
        self.word = word or (lambda key, value: value)     # a choice in words (wp/app/form_words.py)
        self.field = field
        self.ids = []
        self.tr_text = tr
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.table = QTableWidget(0, len(field.columns))
        short = {c.key: tr("form.col." + c.key) for c in field.columns}     # package 73: a short head, the long name in the hover
        self.table.setHorizontalHeaderLabels([label(tr, k) if v == "form.col." + k else v for k, v in short.items()])
        self.least = int(self.fontMetrics().height() * forms.DEF["table_lines"])
        self.table.setMinimumHeight(self.least)
        self.table.cellChanged.connect(lambda _r, _c: self.changed.emit())
        lay.addWidget(self.table)
        bar = QHBoxLayout()
        self.add_button, self.remove_button = Word(tr("form.row_add")), Word(tr("form.row_remove"))
        cp.by_key(self.remove_button, "row_remove", small=False)
        self.add_button.clicked.connect(lambda: self.add_row())
        self.remove_button.clicked.connect(lambda: self.remove_row())
        bar.addWidget(self.add_button)
        bar.addWidget(self.remove_button)
        bar.addStretch(1)
        lay.addLayout(bar)
        if field.table.get("one"):
            cp.grey(self.add_button, not field.value, "one_row")
        if field.table.get("fixed"):       # package 87B: rows the record has, only their columns change
            self.add_button.hide()
            self.remove_button.hide()
        for c, col in enumerate(field.columns):      # package 73: what to write in a column, where it is not plain
            tip = tr("form.tip." + col.key)
            self.table.horizontalHeaderItem(c).setToolTip(label(tr, col.key) if tip == "form.tip." + col.key else tip)
        for row in forms.text(field):
            self.add_row(row)
        self.fit()

    def say(self, text):
        """One line under the table (package 80): what an empty table means."""
        note = QLabel(text)
        note.setObjectName("muted")
        note.setWordWrap(True)
        self.layout().addWidget(note)

    def fit(self):
        """The columns as wide as their words (a long list not wider than COLUMN_MAX), the last one takes the rest."""
        self.table.horizontalHeader().setStretchLastSection(False)
        self.table.resizeColumnsToContents()
        for c in range(self.table.columnCount()):
            self.table.setColumnWidth(c, min(max(self.table.columnWidth(c), COLUMN_MIN), COLUMN_MAX))
        self.table.horizontalHeader().setStretchLastSection(True)
        rows = sum(self.table.rowHeight(r) for r in range(min(self.table.rowCount(), ROWS_SHOWN)))
        edges = self.table.frameWidth() + self.table.horizontalScrollBar().sizeHint().height()
        self.table.setMinimumHeight(max(self.least, self.table.horizontalHeader().sizeHint().height() + rows + edges))

    def choice(self, key, value):
        """A choice in words; an empty one has no word."""
        return self.word(key, value) if value else value

    def add_row(self, row=None):
        row = row or form_tables.default_row(self.field)
        r = self.table.rowCount()
        self.table.insertRow(r)
        self.ids.append(row.get(form_tables.ID, ""))
        for c, col in enumerate(self.field.columns):
            value = row.get(col.key, "")
            rows = form_picks.picks(col.key)
            if rows is not None:
                w = number_box(rows, value, col.empty or value == "")
                w.currentIndexChanged.connect(lambda _i: self.changed.emit())
                self.table.setCellWidget(r, c, w)
            elif col.choices is not None or col.kind == forms.BOOL:
                w = popups.Combo()
                w.setEditable(col.kind == forms.TEXT)      # package 73: an open list takes a typed text too
                if col.kind == forms.BOOL:
                    value = YES_NO[bool(value)][0]
                for ch, word in YES_NO if col.kind == forms.BOOL else ():      # package 68: a yes / no column is a choice
                    w.addItem(self.tr_text(word), ch)
                for ch in col.choices or ():
                    w.addItem(self.texts.get(col.key, {}).get(ch) or self.choice(col.key, ch) or "-", ch)
                if not value and col.empty and col.choices and w.findData("") < 0:
                    w.insertItem(0, "-", "")         # package 77: a key the row does not have is shown as nothing, not as the first choice
                i = w.findData(value)
                if i < 0 and value:
                    w.addItem(value, value)
                    i = w.count() - 1
                w.setCurrentIndex(max(i, 0))
                w.currentIndexChanged.connect(lambda _i: self.changed.emit())
                if w.isEditable():
                    w.lineEdit().setCursorPosition(0)
                    w.editTextChanged.connect(lambda _t: self.changed.emit())
                self.table.setCellWidget(r, c, w)
            else:
                self.table.setItem(r, c, QTableWidgetItem(value))
        if self.field.table.get("one"):
            cp.grey(self.add_button, False, "one_row")
        self.fit()
        self.changed.emit()
        return r

    def remove_row(self, r=None):
        r = self.table.currentRow() if r is None else r
        if r < 0 or r >= self.table.rowCount():
            return False
        self.table.removeRow(r)
        del self.ids[r]
        if self.field.table.get("one"):
            self.add_button.setEnabled(True)
        self.changed.emit()
        return True

    def set_cell(self, r, key, value):
        """Tests: type a value into a cell."""
        c = [col.key for col in self.field.columns].index(key)
        w = self.table.cellWidget(r, c)
        if isinstance(w, QComboBox):
            i = w.findData(value)
            if i < 0:
                w.addItem(value, value)
                i = w.count() - 1
            w.setCurrentIndex(i)
        else:
            self.table.setItem(r, c, QTableWidgetItem(value))

    def rows(self):
        out = []
        for r in range(self.table.rowCount()):
            d = {form_tables.ID: self.ids[r]}
            for c, col in enumerate(self.field.columns):
                w = self.table.cellWidget(r, c)
                if isinstance(w, QComboBox):
                    i = w.currentIndex()
                    if w.isEditable() and w.itemText(i) != w.currentText():      # package 77: two entries may have one name
                        i = w.findText(w.currentText())
                    d[col.key] = (w.itemData(i) or "") if i >= 0 else w.currentText().strip()
                else:
                    item = self.table.item(r, c)
                    d[col.key] = item.text() if item is not None else ""
            out.append(d)
        return out
