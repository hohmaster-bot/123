"""Settings > "Quick access" > "Rolls" (package 79b part E): the format of the copied text, which rolls of an attack are written; package 86 R: where a roll goes (the clipboard, or also into the chat of Roll20),
the browser, "Open Roll20", three steps in words and "Check"."""
from PySide6.QtWidgets import QCheckBox, QComboBox, QFormLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from wp.app import roll_read as rr
from wp.app import roll_text as rt
from wp.app import strikes as st
from wp.app import throw_way as tw
from wp.ui import popups
from wp.ui import roll20_ui as r20
from wp.ui.flow_layout import FlowLayout
from wp.ui import components as cp

TICKS = tuple("roll_" + p for p in rt.PARTS)
APART = "roll_lucky_apart"                 # the lucky attack when the damage has its own button
CHECKS = TICKS + (APART,)
WORDS = {APART: "roll.tick.lucky"}
BY_WAY = {"roll_lucky": False, "roll_damage": False, APART: True}          # shown when the damage is apart / together
LEAST_LETTERS = 24                          # of the closed list of the browsers (UI)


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
        self.target_name, self.target = QLabel(), popups.Combo()
        for t in tw.WAYS:
            self.target.addItem(t, t)
        self.target.activated.connect(lambda i: self.set_way(self.target.itemData(i)))
        form.addRow(self.target_name, self.target)
        self._roll20(lay)
        more = QFormLayout()
        more.setRowWrapPolicy(QFormLayout.WrapLongRows)
        lay.addLayout(more)
        self.format_name, self.format = QLabel(), popups.Combo()
        for f in rt.FORMATS:
            self.format.addItem(f, f)
        self.format.activated.connect(lambda i: self.set("roll_format", self.format.itemData(i)))
        more.addRow(self.format_name, self.format)
        self.way_name, self.way = QLabel(), popups.Combo()          # package 87A M6a
        for w in (st.APART, st.TOGETHER):
            self.way.addItem(w, w)
        self.way.activated.connect(lambda i: self.set(st.SETTING, self.way.itemData(i)))
        more.addRow(self.way_name, self.way)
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
        self.browser_name, self.browser = QLabel(), popups.Combo()
        self.browser.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.browser.setMinimumContentsLength(LEAST_LETTERS)          # the long words show whole in the open list
        self.browser.activated.connect(lambda i: self.set(r20.BROWSER, self.browser.itemData(i)))
        form.addRow(self.browser_name, self.browser)
        row = FlowLayout()
        self.open, self.check, self.again, self.point = (QPushButton() for _i in range(4))
        self.again.clicked.connect(lambda _=False: (self.win.roll20.look_again(), self.refresh(self.win.session)))
        self.point.clicked.connect(lambda _=False: self.point_at())
        self.open.clicked.connect(lambda _=False: self.win.roll20.open())
        self.check.clicked.connect(lambda _=False: self.win.roll20.check())
        for b in (self.open, self.check, self.again, self.point):
            row.addWidget(b)
        box.addLayout(row)
        self.read, self.try_it = QCheckBox(), QPushButton()          # package 95R B3
        self.read.toggled.connect(lambda on: self.set(rr.SETTING, bool(on)))
        self.try_it.clicked.connect(lambda _=False: self.win.roll20.try_reading())
        reading = FlowLayout()
        reading.addWidget(self.read)
        reading.addWidget(self.try_it)
        box.addLayout(reading)
        self.steps, self.facts = QLabel(), QLabel()
        for label in (self.steps, self.facts):
            label.setObjectName("message")
            label.setWordWrap(True)
            box.addWidget(label)
        lay.addWidget(self.roll20)
        self.roll20.hide()
        if getattr(self.win, "roll20", None) is not None:
            self.win.roll20.listeners.append(self.show_facts)

    def point_at(self):
        path = self.win.ask_path(self.win.tr("roll20.point_title"), kinds="*.exe")
        if path and self.win.roll20.point_at(path):
            self.refresh(self.win.session)

    def show_facts(self):
        was, self._busy = self._busy, True             # the check may have switched the reading on or off
        self.read.setChecked(bool(self.win.session.setting(rr.SETTING)))
        self._busy = was
        self.facts.setText(self.win.roll20.facts)
        self.facts.setVisible(bool(self.win.roll20.facts))

    def set(self, key, value):
        if not self._busy:
            self.win.set_setting(key, value)

    def set_way(self, way):
        """One choice, kept in the two settings of before (wp/app/throw_way.py)."""
        for key, value in tw.fields(way):
            if self.win.session.setting(key) != value:
                self.set(key, value)

    def retranslate(self, tr):
        self.title.setText(tr("roll.box"))
        self.target_name.setText(tr("roll.target"))
        for i in range(self.target.count()):
            self.target.setItemText(i, tr("roll.target." + self.target.itemData(i)))
        self.browser_name.setText(tr("roll20.browser"))
        self.open.setText(tr("roll20.open"))
        self.check.setText(tr("roll20.check"))
        self.again.setText(tr("roll20.again"))
        self.point.setText(tr("roll20.point"))
        self.check.setToolTip(tr("roll20.check_tip"))
        self.read.setText(tr("roll_read.tick"))
        self.read.setToolTip(tr("settings.roll_read.desc"))
        self.try_it.setText(tr("roll_read.try"))
        self.try_it.setToolTip(tr("roll_read.try_tip"))
        self.format_name.setText(tr("roll.format"))
        for i in range(self.format.count()):
            self.format.setItemText(i, tr("roll.format." + self.format.itemData(i)))
        for key, box in self.checks.items():
            box.setText(tr(WORDS.get(key) or "roll.tick." + key.split("_")[1]))
        self.way_name.setText(tr("roll.damage_way"))
        for i in range(self.way.count()):
            self.way.setItemText(i, tr("roll.damage_way." + self.way.itemData(i)))

    def _show_roll20(self, session):
        thrower = getattr(self.win, "roll20", None)
        on = thrower is not None and thrower.on()
        self.roll20.setVisible(on)
        if not on:
            return
        self.browser.clear()
        for bid, words, here in thrower.listed():
            self.browser.addItem(words, bid)
            self.browser.model().item(self.browser.count() - 1).setEnabled(here)
        now = thrower.browser()
        self.browser.setCurrentIndex(self.browser.findData(now.bid if now else ""))
        self.browser.setToolTip(self.browser.currentText())
        for button in (self.open, self.check, self.try_it):
            cp.grey(button, now is not None, "no_browser")
        self.steps.setText(self.win.tr("roll20.steps" if now else "roll20.no_browser"))
        self.show_facts()

    def refresh(self, session):
        self._busy = True
        try:
            self.target.setCurrentIndex(max(0, self.target.findData(tw.now(session))))
            self._show_roll20(session)
            self.format.setCurrentIndex(max(0, self.format.findData(session.setting("roll_format"))))
            for key, box in self.checks.items():
                box.setChecked(bool(session.setting(key)))
                box.setVisible(BY_WAY.get(key, st.apart(session)) == st.apart(session))
            self.way.setCurrentIndex(max(0, self.way.findData(session.setting(st.SETTING))))
        finally:
            self._busy = False
