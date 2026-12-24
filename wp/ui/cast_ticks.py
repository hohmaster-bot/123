"""The row "For the next spell" above the spells (package 87A2 A5 group 3): one tick per ability that goes with a cast; it is
good for one cast, which pays its price (commands/press_cmds.cast_ticks). Hidden while the character has none."""
from PySide6.QtWidgets import QCheckBox, QLabel, QWidget

from wp.app import throw_rows as tw
from wp.ui.flow_layout import FlowLayout
from wp.ui.creation_widgets import clear


class CastTicks(QWidget):
    def __init__(self, page):
        super().__init__(page)
        self.page, self.boxes = page, {}
        self.line = FlowLayout()
        self.line.setContentsMargins(0, 0, 0, 0)
        self.setLayout(self.line)

    def show_data(self, tr, s):
        clear(self.line)
        self.boxes = {}
        found = tw.active_ticks(s.character)
        self.setVisible(bool(found))
        if not found:
            return
        self.line.addWidget(QLabel(tr("cast_tick.title")))
        on = tw.ticks_of(s)
        for fid, aid, a, f in found:
            box = self.boxes[(fid, aid)] = QCheckBox(a.name)
            box.setChecked((fid, aid) in on)
            box.setToolTip(f.text.split("\n\n", 1)[-1])
            box.toggled.connect(lambda _on, k=(fid, aid): tw.toggle(s, *k))
            self.line.addWidget(box)
