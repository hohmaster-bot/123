"""Settings > "Quick access" > "Copying rolls" (package 79b part E): the format of the copied text, what the attack
button does, which rolls of an attack are written."""
from PySide6.QtWidgets import QCheckBox, QComboBox, QFormLayout, QLabel, QVBoxLayout, QWidget

from wp.app import roll_text as rt

TICKS = tuple("roll_" + p for p in rt.PARTS)
CHECKS = ("roll_button_copies",) + TICKS


class RollBox(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win, self._busy = win, False
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.title = QLabel()
        self.title.setObjectName("block_title")
        lay.addWidget(self.title)
        form = QFormLayout()
        form.setRowWrapPolicy(QFormLayout.WrapLongRows)
        lay.addLayout(form)
        self.format_name, self.format = QLabel(), QComboBox()
        for f in rt.FORMATS:
            self.format.addItem(f, f)
        self.format.activated.connect(lambda i: self.set("roll_format", self.format.itemData(i)))
        form.addRow(self.format_name, self.format)
        self.checks = {}
        for key in CHECKS:
            box = self.checks[key] = QCheckBox()
            box.toggled.connect(lambda on, k=key: self.set(k, bool(on)))
            form.addRow(box)

    def set(self, key, value):
        if not self._busy:
            self.win.set_setting(key, value)

    def retranslate(self, tr):
        self.title.setText(tr("roll.box"))
        self.format_name.setText(tr("roll.format"))
        for i in range(self.format.count()):
            self.format.setItemText(i, tr("roll.format." + self.format.itemData(i)))
        for key, box in self.checks.items():
            box.setText(tr("roll.button_copies" if key == "roll_button_copies" else "roll.tick." + key.split("_")[1]))

    def refresh(self, session):
        self._busy = True
        try:
            self.format.setCurrentIndex(max(0, self.format.findData(session.setting("roll_format"))))
            for key, box in self.checks.items():
                box.setChecked(bool(session.setting(key)))
        finally:
            self._busy = False
