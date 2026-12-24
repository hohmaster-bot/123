"""Settings > "Quick access" > "Rolls" (package 79b part E): the format of the copied text, what the attack button does,
which rolls of an attack are written; package 86 R: where a roll goes (the clipboard, or also into the chat of Roll20),
the browser, "Open Roll20", three steps in words and "Check"."""
from PySide6.QtWidgets import QCheckBox, QComboBox, QFormLayout, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from wp.app import roll_text as rt
from wp.ui import roll20_ui as r20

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
        self.target_name, self.target = QLabel(), QComboBox()
        for t in r20.TARGETS:
            self.target.addItem(t, t)
        self.target.activated.connect(lambda i: self.set(r20.TARGET, self.target.itemData(i)))
        form.addRow(self.target_name, self.target)
        self._roll20(lay)
        more = QFormLayout()
        more.setRowWrapPolicy(QFormLayout.WrapLongRows)
        lay.addLayout(more)
        self.format_name, self.format = QLabel(), QComboBox()
        for f in rt.FORMATS:
            self.format.addItem(f, f)
        self.format.activated.connect(lambda i: self.set("roll_format", self.format.itemData(i)))
        more.addRow(self.format_name, self.format)
        self.checks = {}
        for key in CHECKS:
            box = self.checks[key] = QCheckBox()
            box.toggled.connect(lambda on, k=key: self.set(k, bool(on)))
            more.addRow(box)

    def _roll20(self, lay):
        """What shows only when the rolls go into Roll20."""
        self.roll20 = QWidget()
        box = QVBoxLayout(self.roll20)
        box.setContentsMargins(0, 0, 0, 0)
        form = QFormLayout()
        form.setRowWrapPolicy(QFormLayout.WrapLongRows)
        box.addLayout(form)
        self.browser_name, self.browser = QLabel(), QComboBox()
        self.browser.activated.connect(lambda i: self.set(r20.BROWSER, self.browser.itemData(i)))
        form.addRow(self.browser_name, self.browser)
        row = QHBoxLayout()
        self.open, self.check = QPushButton(), QPushButton()
        self.open.clicked.connect(lambda _=False: self.win.roll20.open())
        self.check.clicked.connect(lambda _=False: self.win.roll20.check())
        for b in (self.open, self.check):
            row.addWidget(b)
        row.addStretch(1)
        box.addLayout(row)
        self.steps, self.facts = QLabel(), QLabel()
        for label in (self.steps, self.facts):
            label.setObjectName("message")
            label.setWordWrap(True)
            box.addWidget(label)
        lay.addWidget(self.roll20)
        self.roll20.hide()
        if getattr(self.win, "roll20", None) is not None:
            self.win.roll20.listeners.append(self.show_facts)

    def show_facts(self):
        self.facts.setText(self.win.roll20.facts)
        self.facts.setVisible(bool(self.win.roll20.facts))

    def set(self, key, value):
        if not self._busy:
            self.win.set_setting(key, value)

    def retranslate(self, tr):
        self.title.setText(tr("roll.box"))
        self.target_name.setText(tr("roll.target"))
        for i in range(self.target.count()):
            self.target.setItemText(i, tr("roll.target." + self.target.itemData(i)))
        self.browser_name.setText(tr("roll20.browser"))
        self.open.setText(tr("roll20.open"))
        self.check.setText(tr("roll20.check"))
        self.check.setToolTip(tr("roll20.check_tip"))
        self.steps.setText(tr("roll20.steps"))
        self.format_name.setText(tr("roll.format"))
        for i in range(self.format.count()):
            self.format.setItemText(i, tr("roll.format." + self.format.itemData(i)))
        for key, box in self.checks.items():
            box.setText(tr("roll.button_copies" if key == "roll_button_copies" else "roll.tick." + key.split("_")[1]))

    def _show_roll20(self, session):
        thrower = getattr(self.win, "roll20", None)
        on = thrower is not None and thrower.on()
        self.roll20.setVisible(on)
        if not on:
            return
        self.browser.clear()
        for b in thrower.browsers():
            self.browser.addItem(b.name, b.bid)
        now = thrower.browser()
        self.browser.setCurrentIndex(max(0, self.browser.findData(now.bid if now else "")))
        for button in (self.open, self.check):
            button.setEnabled(now is not None)
        if now is None:
            self.steps.setText(self.win.tr("roll20.no_browser"))
        self.show_facts()

    def refresh(self, session):
        self._busy = True
        try:
            self.target.setCurrentIndex(max(0, self.target.findData(session.setting(r20.TARGET))))
            self._show_roll20(session)
            self.format.setCurrentIndex(max(0, self.format.findData(session.setting("roll_format"))))
            for key, box in self.checks.items():
                box.setChecked(bool(session.setting(key)))
        finally:
            self._busy = False
