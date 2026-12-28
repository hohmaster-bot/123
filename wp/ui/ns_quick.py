"""The quick cells of the new main screen (package 94 B.9): one row of ten cells and an arrow that opens the rest over the block above.
The cells, their keys and what they hold are those of quick_panel.py; the first row has the keys 1 ... 0, the next ones Ctrl."""
from PySide6.QtWidgets import QHBoxLayout, QWidget

from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui.quick_block import QuickBlock

ROW = 10
SMALL_PAD = "pad_y"


class NewQuick(QuickBlock):
    def __init__(self, pid, item, shell):
        super().__init__(pid, item, shell)
        self.box.removeWidget(self.head)
        self.area.takeWidget()
        self.old = nk.store(self)
        self.area = self.inner = None
        self.opened, self.rect, self.scaled = False, None, 1.0
        self.panel.columns = ROW                   # its cells are 52 x 36, ten in a row
        holder = QWidget()
        holder.setObjectName("list_inner")
        self.line = QHBoxLayout(holder)
        self.line.setContentsMargins(0, 0, 0, 0)
        self.line.addWidget(self.panel, 1)
        self.gear.setParent(None)
        self.line.addWidget(self.gear)
        self.high = "quick_h"
        self.fold = nk.Button("", "b", look=lk.OPEN)
        self.fold.clicked.connect(lambda _=False: self.toggle())
        self.line.addWidget(self.fold)
        self.box.addWidget(holder)

    def set_scale(self, scale, tight=False):
        self.scaled = self.scale = scale
        self.high = "quick_h_tight" if tight else "quick_h"
        nk.margins(self.box, scale, y=SMALL_PAD)
        self.line.setSpacing(nk.px(scale, "between_x"))
        self.fold.setFixedWidth(nk.px(scale, "fold_w"))
        self.panel.gap = nk.px(scale, "between_x")
        self.panel.box = (self.place_width(), nk.px(scale, self.high))
        self.panel.shown_rows = self.rows()
        self.panel.place()
        self.stale = True

    def place_width(self):
        """Ten equal places over the whole width: a digit never leaves its place."""
        room = self.room(self.width()) - (self.fold.width() + self.line.spacing() if self.all_rows() > 1 else 0)
        return max(nk.px(self.scaled, "quick_w") // 2, (room - (ROW - 1) * nk.px(self.scaled, "between_x")) // ROW)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.panel.box = (self.place_width(), nk.px(self.scaled, self.high))
        self.panel.place()

    def set_gap(self, _gap):
        self.set_scale(self.scaled, self.high != "quick_h")

    def set_cell(self, px):
        pass

    def set_fold(self, fold, one_row):
        pass

    def all_rows(self):
        return max(1, -(-self.panel.data["cells"] // ROW))

    def rows(self):
        return self.all_rows() if self.opened else 1

    def _height(self, rows):
        h = nk.px(self.scaled, self.high)
        return rows * h + (rows - 1) * nk.px(self.scaled, "between_x") + self.frame_height()

    def least_width(self):
        return ROW * (nk.px(self.scaled, "quick_w") // 2)

    def least_height(self, width):
        return self._height(1)

    def want_height(self, width):
        return self._height(1)

    def toggle(self):
        self.opened = not self.opened
        self.panel.shown_rows = self.rows()
        self.arranged()
        self.panel.place()

    def arranged(self):
        """One row stands in its place; the opened rows grow upwards over the block above."""
        nk.paint(self.fold, "shown", self.opened)
        self.fold.setVisible(self.all_rows() > 1)
        if self.opened and self.parentWidget() is not None:
            low = self.geometry().bottom() + 1
            h = self._height(self.rows())
            self.setGeometry(self.x(), max(0, low - h), self.width(), h)
            self.raise_()
        elif self.height() != self._height(1) and self.parentWidget() is not None:
            low = self.geometry().bottom() + 1
            self.setGeometry(self.x(), low - self._height(1), self.width(), self._height(1))

    def _show(self):
        super()._show()
        if self._tr is None or self.session is None:
            return
        self.gear.setVisible(bool(self.session.editor_mode))
        self.fold.setToolTip(self._tr("ns.quick_fold"))
        self.panel.shown_rows = self.rows()
        first = next((i for i, c in enumerate(self.panel.data["layout"]) if not c), None)
        for i, c in enumerate(self.panel.cells):
            c.set_bare(not c.cell and i != first, i == first)
        self.set_scale(self.scaled, self.high != "quick_h")
