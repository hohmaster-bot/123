"""A layout that wraps its widgets onto further rows when the width is short (package 60 P6: a row of Russian buttons
in the narrow right column was squeezed until the words were cut; now every button keeps its full text).
FlowLayout(spacing): addWidget / addStretch (a stretch is ignored: rows are left-aligned); heightForWidth follows the
rows, so the page grows down instead of cutting the texts.
"""
from PySide6.QtCore import QPoint, QRect, QSize, Qt
from PySide6.QtWidgets import QLayout, QSizePolicy

GAP = 4


class FlowLayout(QLayout):
    def __init__(self, parent=None, spacing=GAP):
        super().__init__(parent)
        self._items = []
        self._gap = spacing
        self.setContentsMargins(0, 0, 0, 0)

    def addItem(self, item):
        self._items.append(item)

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
            size = size.expandedTo(it.minimumSize())
        m = self.contentsMargins()
        return size + QSize(m.left() + m.right(), m.top() + m.bottom())

    def _place(self, rect, test):
        m = self.contentsMargins()
        r = rect.adjusted(m.left(), m.top(), -m.right(), -m.bottom())
        x, y, line = r.x(), r.y(), 0
        for it in self._items:
            w = it.widget()
            if w is not None and w.isHidden():
                continue
            hint = it.sizeHint()
            nx = x + hint.width() + self._gap
            if nx - self._gap > r.right() + 1 and line > 0:
                x, y = r.x(), y + line + self._gap
                nx, line = x + hint.width() + self._gap, 0
            if not test:
                it.setGeometry(QRect(QPoint(x, y), hint))
            x, line = nx, max(line, hint.height())
        return y + line - rect.y() + m.bottom()


def fit_columns(table):
    """Columns as wide as their texts AND their header words (package 60 P6): the style sheet is applied first (a
    hidden tab is not polished yet, so its header padding was not counted and the Russian header words were cut)."""
    table.ensurePolished()
    for h in (table.horizontalHeader(), table.verticalHeader()):
        h.ensurePolished()
    table.resizeColumnsToContents()
    head = table.horizontalHeader()
    for i in range(table.columnCount()):
        if not head.isSectionHidden(i) and head.sectionSize(i) < head.sectionSizeHint(i):
            head.resizeSection(i, head.sectionSizeHint(i))


def flow_policy(widget):
    """A widget holding a FlowLayout grows in height with its rows."""
    p = widget.sizePolicy()
    p.setHeightForWidth(True)
    p.setVerticalPolicy(QSizePolicy.Preferred)
    widget.setSizePolicy(p)
