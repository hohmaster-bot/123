"""The quick access of the main window (package 34; a block of its own since package 70, stage 4: UI/DESIGN_SYSTEM.md
10.4, 12.3): the grid of the player's quick buttons (Session.quick_view: the profile fields quick_cells 4-16 and
quick_columns; a click = Session.run_quick).

There are never more columns than fit without cutting a word; a narrow block gets more rows. In a small window one row is
always there and the rest scrolls (layout_spec.json "one_row")."""
from PySide6.QtWidgets import QGridLayout, QPushButton, QWidget

from wp.i18n import i18n
from wp.ui import combat_logic as cl
from wp.ui.blocks import Block
from wp.ui.screen_blocks import SB
from wp.ui.status_blocks import _clear

ALL = 100000                           # px: "never less than everything" (no scroll)


class QuickBlock(Block):
    def __init__(self, pid, item, shell):
        super().__init__(pid, item, shell)
        inner = QWidget()
        inner.setObjectName("list_inner")
        self.grid = QGridLayout(inner)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.box.addWidget(self.scrolling(inner, ALL), 1)
        self._tr = self.session = None
        self.quick, self.cells, self.columns, self.one_row = {}, [], 0, False

    def set_gap(self, gap):
        super().set_gap(gap)
        self.grid.setSpacing(max(1, gap // 2))

    def set_fold(self, fold, one_row):
        self.one_row = one_row

    # ------------------------------------------------------------ the sizes
    def _cell(self):
        """(the widest, the highest) cell."""
        hints = [b.sizeHint() for b in self.cells] or [self.sizeHint()]
        return max(h.width() for h in hints), max(h.height() for h in hints)

    def shape(self, room):
        """(cells, columns, rows) for this width: the columns of the profile, or fewer."""
        q = SB["quick"]
        n, want, _rows = cl.grid_shape(self.quick.get("cells") or q["default"], self.quick.get("columns"), q["lo"], q["hi"])
        gap = self.grid.spacing()
        return cl.grid_shape(n, min(want, (room + gap) // (self._cell()[0] + gap)), q["lo"], q["hi"])

    def content_width(self):
        return self._cell()[0]

    def content_height(self, room):
        _n, _cols, rows = self.shape(room)
        return rows * self._cell()[1] + (rows - 1) * self.grid.spacing()

    def least_content(self, room):
        return self._cell()[1] if self.one_row else self.content_height(room)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._place()

    def _place(self):
        """The cells in their columns for the width of now."""
        cols = self.shape(self.room(self.width()))[1]
        if cols == self.columns and self.grid.count() == len(self.cells):
            return
        self.columns = cols
        for b in self.cells:
            self.grid.removeWidget(b)
        for i, b in enumerate(self.cells):
            self.grid.addWidget(b, i // cols, i % cols)
        for c in range(self.grid.columnCount()):
            self.grid.setColumnStretch(c, 1 if c < cols else 0)
        last = (len(self.cells) + cols - 1) // cols
        for r in range(self.grid.rowCount() + 1):
            self.grid.setRowStretch(r, 1 if r == last else 0)

    # ------------------------------------------------------------ show
    def retranslate(self, tr):
        super().retranslate(tr)
        self._tr = tr
        self._show()

    def refresh(self, session):
        super().refresh(session)
        self._read(session)

    def apply_look(self, colors, scale, session):
        """A settings change (the quick buttons, the profile fields) reads the grid again."""
        self._read(session)

    def _read(self, session):
        self.session = session
        if session.character is not None:
            self.quick = session.quick_view("classic")
        self._show()

    def _show(self):
        if self._tr is None or self.session is None:
            return
        q = SB["quick"]
        n = cl.grid_shape(self.quick.get("cells") or q["default"], self.quick.get("columns"), q["lo"], q["hi"])[0]
        buttons = list(self.quick.get("buttons", ()))[:n]
        _clear(self.grid)
        self.cells = []
        for i in range(n):
            b = QPushButton(buttons[i][1] if i < len(buttons) else "")
            b.setObjectName("quick_cell")
            b.setEnabled(i < len(buttons))
            if i < len(buttons):
                b.clicked.connect(lambda _=False, bid=buttons[i][0]: self.quick_press(bid))
            b.setParent(self.inner)
            b.ensurePolished()
            self.cells.append(b)
        self.stale = True
        self._place()

    def quick_press(self, bid):
        """The result stands in the message line of the combat actions; without that block a refusal opens its own."""
        combat = self.win.blocks.get("combat") if self.win is not None else None
        r = self.session.run_quick(bid)
        if combat is not None:
            return combat._result(r)
        if not r.ok and self.win is not None:
            self.win.message(i18n.text_for(r, self.win.lang()))
        return r
