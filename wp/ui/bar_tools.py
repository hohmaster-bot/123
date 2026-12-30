"""The thickness of the resource bars in the editor mode (package 75 B2): a line at the top of the resources block: the
group and its thickness in px. The same setting as Settings > Advanced (wp/app/bar_sizes.py), kept in the design profile."""
from PySide6.QtWidgets import QLabel, QSpinBox, QWidget

from wp.app import bar_sizes as bs
from wp.ui import popups
from wp.ui.flow_layout import FlowLayout
from wp.ui.shell_data import SHELL


class BarTools(QWidget):
    def __init__(self, block):
        super().__init__()
        self.block, self._busy = block, False
        lay = FlowLayout()
        self.setLayout(lay)
        self.label, self.group, self.size = QLabel(), popups.Combo(), QSpinBox()
        for g in bs.GROUPS:
            self.group.addItem(g, g)
        self.size.setRange(*SHELL["flask_height"])
        self.size.setKeyboardTracking(False)
        self.group.currentIndexChanged.connect(lambda _i: self._value())
        self.size.valueChanged.connect(self.change)
        for w in (self.label, self.group, self.size):
            lay.addWidget(w)
        self.hide()

    def show_data(self, tr, session):
        self.setVisible(bool(session.editor_mode))
        self._busy = True
        self.label.setText(tr("bars.thickness"))
        self.size.setSuffix(tr("bars.px"))
        self.size.setToolTip(tr("bars.tip"))
        for i, g in enumerate(bs.GROUPS):
            self.group.setItemText(i, tr(bs.LABELS[g]))
        self._busy = False
        self._value()

    def _value(self):
        if self.block.session is not None:
            self._busy = True
            self.size.setValue(int(bs.size(self.block.session, self.group.currentData())[bs.H]))
            self._busy = False

    def change(self, value):
        if self._busy or self.block.win is None or not self.block.session.editor_mode:
            return None
        new = bs.changed(self.block.session, self.group.currentData(), bs.H, value)
        return None if new is None else self.block.win.set_setting(bs.SETTING, new)
