"""The quick access block of the main window (package 34; package 74: the panel of UI/DESIGN_SYSTEM.md 10.4): the panel
(quick_panel.py) at the bottom of the centre column; its name and the gear are there only in the editor mode.

There are never more columns than fit; a narrow block gets more rows. In a small window one row is always there and the rest
scrolls (layout_spec.json "one_row"); the cell is 48 px, 40 in a small window ("quick" of the squeeze step)."""
from PySide6.QtCore import QSize
from PySide6.QtWidgets import QHBoxLayout, QPushButton, QVBoxLayout, QWidget

from wp.i18n import i18n
from wp.ui import components as cp
from wp.ui.blocks import Block
from wp.ui.layout_spec import SPEC
from wp.ui.quick_panel import QuickPanel, gear_icon

ALL = 100000                           # px: "never less than everything" (no scroll)
GEAR = 16                              # px at 100 %: the picture of the gear


class QuickBlock(Block):
    def __init__(self, pid, item, shell):
        super().__init__(pid, item, shell)
        self.box.removeWidget(self.title)
        self.head = QWidget()                  # the editor mode: the name and the gear
        row = QHBoxLayout(self.head)
        row.setContentsMargins(0, 0, 0, 0)
        row.addWidget(self.title)
        self.gear = QPushButton()
        self.gear.setObjectName("small")
        self.gear.clicked.connect(lambda: self.panel.open_size())
        row.addWidget(self.gear)
        row.addStretch(1)
        self.head.hide()
        self.box.addWidget(self.head)
        inner = QWidget()
        inner.setObjectName("list_inner")
        lay = QVBoxLayout(inner)
        lay.setContentsMargins(0, 0, 0, 0)
        self.panel = QuickPanel(self)
        lay.addWidget(self.panel)
        lay.addStretch(1)
        self.box.addWidget(self.scrolling(inner, ALL), 1)
        self._tr = self.session = None
        self.colors, self.one_row, self.cell_px = {}, False, SPEC["sizes"]["quick"]

    @property
    def cells(self):
        return self.panel.cells[:self.panel.data["cells"]]

    # ------------------------------------------------------------ the sizes
    def set_cell(self, px):
        if px != self.cell_px:
            self.cell_px = px
            self._show()

    def set_gap(self, gap):
        super().set_gap(gap)
        self.panel.gap = max(1, gap // 2)
        self.panel.place()

    def set_fold(self, fold, one_row):
        self.one_row = one_row

    def content_width(self):
        return self.panel.side + self.panel.tail()

    def content_height(self, room):
        return self.panel.height_for(room)

    def least_content(self, room):
        return self.panel.height_for(room, 1) if self.one_row else self.content_height(room)

    # ------------------------------------------------------------ show
    def retranslate(self, tr):
        super().retranslate(tr)
        self._tr = tr
        self._show()

    def refresh(self, session):
        super().refresh(session)
        self.session = session
        self._show()

    def apply_look(self, colors, scale, session):
        """A settings change (the cells of the profile, the pictures, the theme)."""
        self.colors, self.session = dict(colors), session
        self._show()

    def _show(self):
        if self._tr is None or self.session is None:
            return
        editing = bool(self.session.editor_mode)
        size = int(GEAR * self.scale)
        self.head.setVisible(editing)
        self.gear.setIcon(gear_icon(str(self.colors.get("text", "#808080")), size))
        self.gear.setIconSize(QSize(size, size))
        self.gear.setText(self._tr("quick.gear"))
        self.gear.setToolTip(self._tr("quick.gear_tip"))
        lang = self.win.lang() if self.win is not None else i18n.BASE
        self.panel.show_data(self.session, self._tr, lang, self.colors, self.scale, int(self.cell_px * self.scale),
                             self.panel.gap, editing)
        self.stale = True

    # ------------------------------------------------------------ the host of the panel
    def run(self, command, **params):
        return self.show_result(self.session.dispatch(command, **params))

    def show_result(self, r):
        """The result stands in the message line of the combat actions; without that block a refusal opens its own."""
        combat = self.win.blocks.get("combat") if self.win is not None else None
        if combat is not None:
            return combat._result(r)
        if not r.ok and self.win is not None:
            self.win.message(i18n.text_for(r, self.win.lang()))
        return r

    def say(self, text, state=cp.WARNING):
        combat = self.win.blocks.get("combat")
        self.win.messages.append(text)
        if combat is None or getattr(getattr(self.win, "creatures", None), "now", ""):     # the sheet is covered
            self.win.status(text)
            return
        cp.say(combat.message, text, state)
        combat.message.show()
        combat.changed()
