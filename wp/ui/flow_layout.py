"""A layout that wraps its widgets onto further rows when the width is short (package 60 P6: a row of Russian buttons
in the narrow right column was squeezed until the words were cut; now every button keeps its full text).
FlowLayout(spacing): addWidget / addStretch (a stretch is ignored: rows are left-aligned); heightForWidth follows the
rows, so the page grows down instead of cutting the texts.
fit_columns(table): the columns by their words; fill_width(table): and then by the width of the page (package 70).
"""
from PySide6.QtCore import QEvent, QObject, QPoint, QRect, QSize, Qt
from PySide6.QtWidgets import QLayout, QSizePolicy, QWidget

from wp.theme import qss

GAP = 4
ROW_AIR = 6                            # px above and under the text of a table row together


class FlowLayout(QLayout):
    def __init__(self, parent=None, spacing=GAP):
        super().__init__(parent)
        self._items = []
        self._gap = spacing
        self.tail = None               # package 87B B-1.1: a text that stands behind the others in the row while it fits
        self.setContentsMargins(0, 0, 0, 0)

    def addItem(self, item):
        self._items.append(item)

    def addWidget(self, widget, _stretch=0):
        """Package 75: a new widget counts at once. Qt shows it only on the next event, and a hidden item has no size, so a
        list rebuilt by a command was measured as empty and its block fell to one line."""
        super().addWidget(widget)
        parent = self.parentWidget()
        if parent is not None and parent.isVisible() and not widget.testAttribute(Qt.WA_WState_ExplicitShowHide):
            widget.show()

    def insertWidget(self, at, widget):
        """Package 70: a widget in the middle of the row (the squares of the actions)."""
        self.addWidget(widget)
        self._items.insert(at, self._items.pop())
        self.invalidate()

    def addStretch(self, _=0):
        """Rows are left-aligned already: kept for the QHBoxLayout API."""
        return None

    def count(self):
        return len(self._items)

    def itemAt(self, i):
        return self._items[i] if 0 <= i < len(self._items) else None

    def takeAt(self, i):
        return self._items.pop(i) if 0 <= i < len(self._items) else None

    def expandingDirections(self):
        return Qt.Orientation(0)

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, width):
        return self._place(QRect(0, 0, width, 0), True)

    def setGeometry(self, rect):
        super().setGeometry(rect)
        self._place(rect, False)

    def sizeHint(self):
        return self.minimumSize()

    def minimumSize(self):
        size = QSize()
        for it in self._items:
            if self.tail is None or it.widget() is not self.tail:      # it wraps: it never asks for a width
                size = size.expandedTo(it.minimumSize())
        m = self.contentsMargins()
        return size + QSize(m.left() + m.right(), m.top() + m.bottom())

    def _place(self, rect, test):
        m = self.contentsMargins()
        r = rect.adjusted(m.left(), m.top(), -m.right(), -m.bottom())
        x, y, line, row = r.x(), r.y(), 0, []
        for it in self._items:
            w = it.widget()
            if w is not None and w.isHidden():
                continue
            hint = it.sizeHint()
            if w is not None and w is self.tail:
                hint = self._tail(w, r.right() + 1 - x if line > 0 else r.width(), r.width())
            nx = x + hint.width() + self._gap
            if nx - self._gap > r.right() + 1 and line > 0:
                self._row(row, y, line, test)
                x, y, row = r.x(), y + line + self._gap, []
                nx, line = x + hint.width() + self._gap, 0
            row.append((it, x, hint))
            x, line = nx, max(line, hint.height())
        self._row(row, y, line, test)
        return y + line - rect.y() + m.bottom()

    @staticmethod
    def _tail(label, left, whole):
        """The explanation of a row: one line behind the buttons while it fits there, else under them over the whole width."""
        label.ensurePolished()
        one = label.fontMetrics().horizontalAdvance(label.text()) + label.fontMetrics().averageCharWidth()
        if one <= left:
            return QSize(one, label.fontMetrics().height())
        return QSize(whole, label.heightForWidth(whole))

    @staticmethod
    def _row(row, y, line, test):
        """Package 67: the items of one row stand on its middle line (a text beside a button is not lifted)."""
        if not test:
            for it, x, hint in row:
                it.setGeometry(QRect(QPoint(x, y + (line - hint.height()) // 2), hint))


def fit_rows(table):
    """Package 67: no row is lower than the smallest hit area (its text may ask for more)."""
    head = table.verticalHeader()
    low = int(qss.load_shell()["min_target"])
    head.setMinimumSectionSize(low)
    head.setDefaultSectionSize(max(low, table.fontMetrics().height() + ROW_AIR))


def fit_columns(table):
    """Columns as wide as their texts AND their header words (package 60 P6): the style sheet is applied first (a
    hidden tab is not polished yet, so its header padding was not counted and the Russian header words were cut)."""
    table.ensurePolished()
    for h in (table.horizontalHeader(), table.verticalHeader()):
        h.ensurePolished()
    fit_rows(table)
    table.resizeColumnsToContents()
    head = table.horizontalHeader()
    for i in range(table.columnCount()):
        if not head.isSectionHidden(i) and head.sectionSize(i) < head.sectionSizeHint(i):
            head.resizeSection(i, head.sectionSizeHint(i))
    _fit_cell_widgets(table)


def _fit_cell_widgets(table):
    """Package 67: the buttons inside a table keep their full texts and height (measured with the style applied)."""
    head, side = table.horizontalHeader(), table.verticalHeader()
    for r in range(table.rowCount()):
        for c in range(table.columnCount()):
            w = table.cellWidget(r, c)
            if w is None:
                continue
            for child in [w] + w.findChildren(QWidget):
                child.ensurePolished()
            if w.layout() is not None:
                w.layout().invalidate()
            need = w.sizeHint() if w.layout() is None else w.layout().sizeHint()     # package 77: a button alone in its cell
            wide = need.width() + table.fontMetrics().height()      # the style keeps a little air round a cell
            if head.sectionSize(c) < wide:
                head.resizeSection(c, wide)
            if side.sectionSize(r) < need.height():
                side.resizeSection(r, need.height())


def _words(text):
    """The words of a cell; the first one keeps the indent before it (a spell under its circle), or it does not fit."""
    words = text.split()
    return [text[:len(text) - len(text.lstrip())] + words[0]] + words[1:] if words else []


FREE_SIGNS = 24                        # the least width of a free column, in signs (UI, not a rule)


class _Filler(QObject):
    """Keeps the columns of one table as wide as its page (package 70: no empty gap on the right of a wide window)."""

    def __init__(self, table):
        super().__init__(table)
        self.table, self.base, self.busy = table, {}, False
        table.viewport().installEventFilter(self)

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Resize:
            self.apply()
        return False

    def measure(self):
        head = self.table.horizontalHeader()
        self.base = {i: head.sectionSize(i) for i in range(self.table.columnCount()) if not head.isSectionHidden(i)}

    def least_first(self):
        """The first column without a cut word: its longest word instead of its longest text (the rest wraps)."""
        t = self.table
        fm = t.fontMetrics()
        texts = [x for _r, x in self.texts()]
        full = max([fm.horizontalAdvance(x) for x in texts], default=0)
        word = max([fm.horizontalAdvance(w) for x in texts for w in _words(x)], default=0)
        return max(self.base[0] - full + word, t.horizontalHeader().sectionSizeHint(0))

    def texts(self):
        t = self.table
        return [(r, t.item(r, 0).text()) for r in range(t.rowCount()) if t.item(r, 0) is not None]

    def wrap_first(self, width):
        """The rows high enough for the wrapped names: Qt rounds a text that is a pixel too long down to one line and then
        cuts it, so the place for the text is measured here (with the fonts of Windows it happens)."""
        fm, side = self.table.fontMetrics(), self.table.verticalHeader()
        room = width - (self.base[0] - max([fm.horizontalAdvance(x) for _r, x in self.texts()], default=0))
        for r, x in self.texts():
            if self.table.columnSpan(r, 0) > 1:      # package 79b: a header row over the whole width has one line
                side.resizeSection(r, fm.height() + ROW_AIR)
                continue
            need = fm.boundingRect(QRect(0, 0, room, room), Qt.TextWordWrap, x).height() + ROW_AIR
            if side.sectionSize(r) < need:
                side.resizeSection(r, need)

    def apply(self):
        free = getattr(self.table, "free_column", None)      # package 86 F3: (column, may hide) takes what is left
        free, may_hide = free if free and free[0] in self.base else (None, False)
        shown = {i for i in range(self.table.columnCount()) if not self.table.horizontalHeader().isSectionHidden(i)}
        if self.busy or not self.base or set(self.base) - {free} != shown - {free}:
            return
        self.busy = True
        head, room, total = self.table.horizontalHeader(), self.table.viewport().width(), sum(self.base.values())
        sizes = dict(self.base)
        if free is not None:
            least = max(head.sectionSizeHint(free), self.table.fontMetrics().averageCharWidth() * FREE_SIGNS)
            total -= sizes[free]
            left = room - total
            hide = may_hide and left < least
            head.setSectionHidden(free, hide)
            sizes[free] = max(least, left)
            total += 0 if hide else sizes[free]
            if hide:
                del sizes[free]
        if free is None and total < room:                           # every column gets its part of the free width
            sizes = {i: w + (room - total) * w // total for i, w in self.base.items()}
        elif 0 in sizes:                           # a little too narrow: the names wrap
            sizes[0] = max(self.least_first(), sizes[0] - (total - room))
        long_ = getattr(self.table, "text_column", None)      # package 79: a long text column, about 90 signs
        if long_ is not None and long_ in sizes and 0 in sizes:
            limit = max(self.base[long_] if total >= room else 0,
                        self.table.fontMetrics().averageCharWidth() * self.table.text_signs)
            if sizes[long_] > limit:
                sizes[0] += sizes[long_] - limit
                sizes[long_] = limit
        for i, w in sizes.items():
            head.resizeSection(i, w)
        if sizes.get(0, 0) < self.base.get(0, 0):
            self.table.resizeRowsToContents()
            self.wrap_first(sizes[0])
            _fit_cell_widgets(self.table)
            self.table.wrapped = True
        elif getattr(self.table, "wrapped", False):   # package 79b: widened again: the rows fall back to their height
            self.table.resizeRowsToContents()
            _fit_cell_widgets(self.table)
            self.table.wrapped = False
        self.busy = False


def fill_width(table):
    """After fit_columns: the columns take the whole width of the page and follow it when the window changes."""
    if not hasattr(table, "filler"):
        table.filler = _Filler(table)
    table.filler.measure()
    table.filler.apply()


def flow_policy(widget):
    """A widget holding a FlowLayout grows in height with its rows."""
    p = widget.sizePolicy()
    p.setHeightForWidth(True)
    p.setVerticalPolicy(QSizePolicy.Preferred)
    widget.setSizePolicy(p)
