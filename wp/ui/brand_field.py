"""The brand line of a thing (package 84 A1): no brand, the character's organisations, the catalog ones, own text. Its
value is one string: "", "org:<oid>", "catalog:<id>" or the plain word typed."""
from PySide6.QtCore import Signal
from PySide6.QtWidgets import QHBoxLayout, QLineEdit, QWidget

from wp.app import org_data
from wp.ui import popups


class BrandField(QWidget):
    changed = Signal()

    def __init__(self, session, tr, value=""):
        super().__init__()
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.combo, self.own = popups.Combo(), QLineEdit()
        for key, text in org_data.brand_choices(session, tr):
            self.combo.addItem(text, key)
        lay.addWidget(self.combo, 1)
        lay.addWidget(self.own, 1)
        self.set_value(value)
        self.combo.currentIndexChanged.connect(lambda _=0: self._chosen())
        self.own.editingFinished.connect(self.changed.emit)

    def set_value(self, value):
        i = self.combo.findData(value)
        if i < 0:
            i = self.combo.findData(org_data.OWN_TEXT)
            self.own.setText(value)
        self.combo.setCurrentIndex(i)
        self.own.setVisible(self.combo.currentData() == org_data.OWN_TEXT)

    def _chosen(self):
        own = self.combo.currentData() == org_data.OWN_TEXT
        self.own.setVisible(own)
        if own:
            self.own.setFocus()
        else:
            self.changed.emit()

    def value(self):
        key = self.combo.currentData()
        return self.own.text().strip() if key == org_data.OWN_TEXT else key
