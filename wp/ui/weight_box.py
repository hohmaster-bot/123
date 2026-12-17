"""The field of a weight in balks (package 72 E, owner 2026-12-17): step 0.1, up to two decimals, a comma or a point."""
from PySide6.QtCore import QLocale
from PySide6.QtWidgets import QDoubleSpinBox

from wp.app import gear_data as gd

STEP, PLACES = 0.1, 2


class WeightBox(QDoubleSpinBox):
    def __init__(self, top):
        super().__init__()
        self.setLocale(QLocale.c())
        self.setDecimals(PLACES)
        self.setSingleStep(STEP)
        self.setRange(0, top)
        self.exact = 0

    def show_weight(self, v):
        """The stored weight: one finer than the field shows comes back unchanged while nobody types another."""
        self.exact = v
        self.setValue(v)

    def weight(self):
        v = gd.tidy(self.value())
        return self.exact if v == gd.tidy(self.exact) else v

    def textFromValue(self, v):
        return str(gd.tidy(v))

    def validate(self, text, pos):
        return super().validate(text.replace(",", "."), pos)

    def valueFromText(self, text):
        return super().valueFromText(text.replace(",", "."))
