"""The one table of what is bought (package 86 T): what, the choice in the row, the price NOW, have, limit, the button.
A row that cannot be done now is grey with its reason in the hover. Package 87A: a table that does not fit its tab takes
the narrow form: "have" and "limit" go, the choice stands under the name; the name, the price and the button are always
seen, nothing scrolls sideways. The exchanges of attention and comfort are not here: wp/ui/action_rows.py. Every press is
a Session command (D25)."""
from PySide6.QtCore import QRect, Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QComboBox, QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget

from wp.ui import components as cp
from wp.ui.flow_layout import fill_width, fit_columns

NAME, CHOICE, PRICE = 0, 1, 2
AIR = 8                                 # px round what stands in a cell of the narrow form (UI)
LEAST_NAME = 90                         # px at 100 %: the name column is never narrower


class Row:
    """One line. key: the id; cells: the texts of the columns but the button; choice: a widget or None; press: what
    the button runs (None = no button); why: the reason it cannot be done now ("" = it can)."""

    def __init__(self, key, cells, choice=None, press=None, label="", why="", tip="", warn=(), head=False):
        self.key, self.cells, self.choice, self.press = key, cells, choice, press
        self.label, self.why, self.tip, self.warn, self.head = label, why, tip, tuple(warn), head


class ActionTable(QTableWidget):
    def __init__(self, columns):
        super().__init__(0, columns)
        self.verticalHeader().setVisible(False)
        self.setSelectionBehavior(QTableWidget.SelectRows)
        self.setSelectionMode(QTableWidget.SingleSelection)
        self.setWordWrap(True)
        self.keys, self.buttons, self.data = [], {}, None
        self.narrow, self.wide_need, self.on_height = False, 0, None

    def fill(self, rows, headers, muted, warn):
        """rows() -> the Row list, made anew for every form of the table (a widget lives in one cell only)."""
        self.data = (rows, headers, muted, warn)
        self._hold(False)
        self._again(False)
        self._form()

    def _again(self, narrow):
        rows, headers, muted, warn = self.data
        self._hold(False)
        self.narrow = narrow
        self._fill(rows(), headers, muted, warn)
        self._hold(narrow)
        if not narrow:                            # measured anew every time: the style may have come since
            self.wide_need = sum(self.filler.base.values()) - self.filler.base[NAME] + self.filler.least_first()

    def _form(self):
        """The wide form while it fits, else the narrow one."""
        room = self.viewport().width()
        if self.narrow and self.wide_need <= room:
            self._again(False)
        if not self.narrow and self.wide_need > room:
            self._again(True)
        narrow = self.narrow
        if narrow:
            self._narrow_sizes()
        if self.on_height is not None:
            self.on_height()

    def _hold(self, narrow):
        """The narrow form sizes its three columns itself: the common filler of the tables rests."""
        self.narrow = narrow
        if hasattr(self, "filler"):
            self.filler.busy = narrow

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.data is not None and event.oldSize().width() != event.size().width():
            self._form()

    def _narrow_sizes(self):
        head, side = self.horizontalHeader(), self.verticalHeader()
        last, room = self.columnCount() - 1, self.viewport().width()
        button = max([b.sizeHint().width() for b in self.buttons.values()], default=0) + AIR + 1      # and the line of the grid (package 91)
        price = max([self.fontMetrics().horizontalAdvance(w) for i in range(self.rowCount())
                     if self.item(i, PRICE) is not None for w in self.item(i, PRICE).text().split()]
                    + [head.sectionSizeHint(PRICE)]) + AIR + AIR
        name = max(LEAST_NAME, room - button - price)
        for c, width in ((last, button), (PRICE, price), (NAME, name)):
            head.resizeSection(c, width)
        fm = self.fontMetrics()
        high = lambda it, width: fm.boundingRect(QRect(0, 0, width - AIR - AIR, room), Qt.TextWordWrap,   # noqa: E731
                                                 it.text()).height() + AIR
        for i in range(self.rowCount()):
            if self.columnSpan(i, NAME) > 1 or self.item(i, NAME) is None:
                continue
            need, cell = high(self.item(i, NAME), name), self.cellWidget(i, NAME)
            if cell is not None:                             # the choice under the words of the name
                cell.layout().setContentsMargins(AIR // 2, need, AIR // 2, 2)
                need += cell.layout().itemAt(0).widget().sizeHint().height() + 2
            if self.item(i, PRICE) is not None:
                need = max(need, high(self.item(i, PRICE), price))
            b = self.cellWidget(i, last)
            side.resizeSection(i, max(need, b.sizeHint().height() if b is not None else 0, side.minimumSectionSize()))

    def _under(self, i, row):
        """The narrow form: the choice under the name in one cell (the words are the item's, above the widget)."""
        cell = QWidget()
        cell.setObjectName("under_name")
        cell.setStyleSheet("QWidget#under_name {background: transparent}")      # the words of the item stay seen
        lay = QVBoxLayout(cell)
        if isinstance(row.choice, QComboBox):
            row.choice.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
            row.choice.setMinimumContentsLength(1)
        lay.addWidget(row.choice)
        cell.setToolTip(self.item(i, NAME).toolTip())
        self.item(i, NAME).setTextAlignment(Qt.AlignTop | Qt.AlignLeft)
        self.setCellWidget(i, NAME, cell)

    def _fill(self, rows, headers, muted, warn):
        keep = self.keys[self.currentRow()] if 0 <= self.currentRow() < len(self.keys) else None
        self.clearSpans()
        self.setRowCount(0)
        self.setRowCount(len(rows))
        self.setHorizontalHeaderLabels(headers[:-1] + [" "] if self.narrow else headers)
        self.keys, self.buttons = [r.key for r in rows], {}
        last = self.columnCount() - 1
        for i, row in enumerate(rows):
            for c, text in enumerate(row.cells[:self.columnCount()]):
                it = QTableWidgetItem(str(text))
                it.setFlags(Qt.ItemIsEnabled if row.head else it.flags() & ~Qt.ItemIsEditable)
                if row.why and c != last:
                    it.setForeground(QColor(muted))
                if c in row.warn:
                    it.setForeground(QColor(warn))
                tip = "\n".join(x for x in (row.why, row.tip) if x)
                if tip:
                    it.setToolTip(tip)
                self.setItem(i, c, it)
            if row.head:
                font = self.item(i, 0).font()
                font.setBold(True)
                self.item(i, 0).setFont(font)
                self.setSpan(i, 0, 1, self.columnCount())
                continue
            if row.choice is not None and self.narrow:
                self._under(i, row)
            elif row.choice is not None:
                self.setCellWidget(i, CHOICE, row.choice)
            if row.press is not None:
                b = cp.by_key(QPushButton(row.label), "buy")
                b.setText(row.label)
                b.setObjectName("small")
                b.setEnabled(not row.why)
                b.setToolTip(row.why or row.tip)
                b.clicked.connect(lambda _=False, f=row.press: f())
                self.setCellWidget(i, last, b)
                self.buttons[row.key] = b
        if keep in self.keys:
            self.selectRow(self.keys.index(keep))
        for c in range(self.columnCount()):             # the narrow form: name, price, button
            self.setColumnHidden(c, self.narrow and c not in (NAME, PRICE, last))
        fit_columns(self)
        fill_width(self)


def reason(tr, win, refusal):
    from wp.i18n import i18n
    from wp.ui.purchase_dialog import refusal_text
    return refusal_text(win, tr, win.lang() if win is not None else i18n.BASE, refusal) if refusal is not None else ""


def muted_color(session, win):
    from wp.theme import qss
    theme = win.theme() if win is not None else session.theme()
    return qss.all_colors(theme, qss.fallback_of(theme))["muted"]


def run_command(page, command, params):
    """One press: the command; the end of a mission shows its window, as from the combat block."""
    r = page.run(command, **params)
    if command == "end_mission" and r is not None and r.ok and page.block.win is not None:
        from wp.ui import mission_window
        mission_window.show_result(page.block.win, r.info, page.window())
    return r
