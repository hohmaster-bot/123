"""Step 1 of the creation window (package 82 B4): name, rule set, the six scores before the race (typed, or the six
rolled numbers given by a click or a drag), level and hit dice, training, money, notes and the kept drafts beside."""
from PySide6.QtCore import QMimeData, Qt, QTimer, QUrl
from PySide6.QtGui import QDesktopServices, QDrag
from PySide6.QtWidgets import (QApplication, QBoxLayout, QComboBox, QDoubleSpinBox, QGridLayout, QLineEdit, QPlainTextEdit,
                               QPushButton, QSpinBox, QVBoxLayout)

from wp.app import creation as cr
from wp.app import creation_view as cv
from wp.ui import auto_scale as asc
from wp.ui import components as cp
from wp.ui import creation_widgets as cw
from wp.ui import popups
from wp.ui import template_block

MIME = "application/x-wipefinder-roll"
SCORE_MAX, LEVEL_MAX, DIE_MAX, TRAINING_MAX, MONEY_MAX = 99, 99, 100, 1000000, 1000000   # input limits (UI)
NOTES_ROWS = 2
SCORE_WIDTH = 92                       # px at scale 1: the field of a score (UI)
AIR = 12                               # px between the two columns (UI)


class Chip(QPushButton):
    """A rolled number: a click picks it up, a drag carries it to a characteristic."""

    def __init__(self, text, index):
        super().__init__(text)
        self.index, self.start = index, None
        self.setObjectName("small")
        self.setCheckable(True)
        self.setAutoDefault(False)

    def mousePressEvent(self, event):
        self.start = event.position().toPoint()
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.start is None or not event.buttons() & Qt.LeftButton:
            return super().mouseMoveEvent(event)
        if (event.position().toPoint() - self.start).manhattanLength() < QApplication.startDragDistance():
            return super().mouseMoveEvent(event)
        drag, data = QDrag(self), QMimeData()
        data.setData(MIME, str(self.index).encode("ascii"))
        data.setText(self.text())
        drag.setMimeData(data)
        self.start = None
        self.setDown(False)
        drag.exec(Qt.MoveAction)


class Slot(QPushButton):
    """The name of a characteristic: takes the picked up number, or the dropped one."""

    def __init__(self, text, on):
        super().__init__(text)
        self.on = on
        self.setObjectName("small")
        self.setAutoDefault(False)
        self.setAcceptDrops(True)
        self.clicked.connect(lambda _=False: QTimer.singleShot(0, self, lambda: on(None)))

    def dragEnterEvent(self, event):
        if event.mimeData().hasFormat(MIME):
            event.acceptProposedAction()

    def dropEvent(self, event):
        index = int(bytes(event.mimeData().data(MIME)).decode("ascii"))
        event.acceptProposedAction()
        QTimer.singleShot(0, self, lambda: self.on(index))


def narrow(box):
    """A list never makes its column wider than its place."""
    box.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
    box.setMinimumContentsLength(1)
    return box


def rolled_numbers(text):
    return [int(x) for x in str(text).replace(",", " ").split() if x.isdigit()]


class BasicsPage(cw.Page):
    def __init__(self, window):
        super().__init__(window)
        self.picked = None             # the index of the picked up rolled number
        self.shape = None              # two columns at the last build?
        self.live = {}                 # {score: (the label of the score, of its modifier)}
        self.need = 0                  # px the two columns take side by side (measured at every build)

    def soft(self):
        """The scores with the race and their modifiers while a number is typed."""
        view = self.session.view("sheet")["ability_table"]
        for a, (current, mod) in self.live.items():
            current.setText(str(view[a]["current"]))
            mod.setText("%+d" % view[a]["mod"])

    # ------------------------------------------------------------ changes
    def later(self, **values):
        """A field was left: the draft takes it on the next event, when it really changed."""
        draft = self.win.draft
        if any(draft.get(k) != v for k, v in values.items()):
            QTimer.singleShot(0, self, lambda: self.session.change(**values))

    def number(self, spin, value, on, focus):
        spin.setValue(value)
        spin.setKeyboardTracking(False)       # a build after the number is typed, not on every digit
        spin.setProperty(cw.FOCUS, focus)
        spin.valueChanged.connect(on)
        return spin

    def set_score(self, ability, value, source=None):
        draft = self.win.draft
        scores, assigned = dict(draft["scores"], **{ability: value}), dict(draft.get("assigned", {}))
        assigned.pop(ability, None)
        if source is not None:
            assigned = {a: i for a, i in assigned.items() if i != source}
            assigned[ability] = source
        self.later(scores=scores, assigned=assigned)

    def give(self, ability, index):
        index = self.picked if index is None else index
        numbers = rolled_numbers(self.win.draft["rolled"])
        if index is None or index >= len(numbers):
            return
        self.picked = None
        self.set_score(ability, numbers[index], index)

    def set_level(self, level):
        self.later(level=level)

    def set_roll(self, at, value):
        rolls = list(self.win.draft["hp_rolls"]) + [0] * max(0, at + 1 - len(self.win.draft["hp_rolls"]))
        rolls[at] = value
        self.later(hp_rolls=rolls)

    def add_level_training(self):
        self.session.change(training=self.win.draft["training"] + cr.level_training(self.win.draft["level"]))

    def empty_character(self):
        main = self.win.main
        self.win.close()
        main.files.new_character()

    def focus_name(self):
        self.name_field.setFocus()
        self.name_field.selectAll()

    # ------------------------------------------------------------ the page
    def wide(self):
        """Two columns while the blocks really fit side by side (package 102, A1: measured, no fixed number)."""
        return self.scroll.viewport().width() >= self.need

    def resized(self):
        if self.shape is not None and self.wide() != self.shape:
            QTimer.singleShot(0, self, self.refresh)

    def build(self, lay):
        draft = self.win.draft
        per = cr.rule_data(draft["rules"])
        left, right = QVBoxLayout(), QVBoxLayout()
        for box, side in ((self._head(draft, per), left), (self._scores(draft, per), right), (self._level(draft), left)):
            side.addWidget(box)
        block = template_block.basics(self)     # package 87C S2
        if block is not None:
            right.addWidget(block)
        for side in (left, right):
            for i in range(side.count()):
                side.itemAt(i).widget().ensurePolished()
        m = lay.contentsMargins()
        self.need = sum(max(side.itemAt(i).widget().minimumSizeHint().width() for i in range(side.count())) for side in (left, right)) + (
            AIR + m.left() + m.right())
        self.shape = self.wide()
        for side in (left, right):
            side.addStretch(1)
        both = QBoxLayout(QBoxLayout.LeftToRight if self.shape else QBoxLayout.TopToBottom)      # package 95.7: no scrolling at 1100 x 700
        both.addLayout(left, 1)
        both.addLayout(right, 1)
        lay.addLayout(both)
        lay.addWidget(self._notes(draft))
        self._drafts(lay)
        lay.addStretch(1)

    def _head(self, draft, per):
        tr = self.tr
        box, lay = cw.frame(tr("creation.who"))
        name = QLineEdit(draft["name"])
        name.setProperty(cw.FOCUS, "name")
        name.setPlaceholderText(tr("shell.new_name"))
        name.editingFinished.connect(lambda: self.later(name=name.text()))
        self.name_field = name
        rules = popups.Combo()
        for e in cv.entries(self.session, "mechanics"):
            rules.addItem(str(e.get("name") or e["id"]), e["id"])
        rules.setCurrentIndex(max(0, rules.findData(draft["rules"])))
        rules.setProperty(cw.FOCUS, "rules")
        rules.activated.connect(lambda _=0: self.later(rules=rules.currentData()))
        grid = QGridLayout()
        grid.addWidget(cw.label(tr("creation.name")), 0, 0)
        grid.addWidget(name, 0, 1)
        grid.addWidget(cw.label(tr("creation.rules")), 1, 0)
        grid.addWidget(narrow(rules), 1, 1)
        grid.setColumnStretch(1, 1)
        lay.addLayout(grid)
        extra = []
        if per.get("link"):
            extra.append(cw.button(tr("creation.rules_link"), lambda: QDesktopServices.openUrl(QUrl(per["link"])),
                                   focus="link", tip=per["link"]))
        extra.append(cw.button(tr("creation.empty"), self.empty_character, focus="empty", tip=tr("creation.empty_tip")))
        lay.addWidget(cw.flow(*extra))
        return box

    def _scores(self, draft, per):
        tr = self.tr
        box, lay = cw.frame(tr("creation.scores"))
        rolled = rolled_numbers(draft["rolled"])
        if per.get("rolls"):
            lay.addWidget(cw.label(tr(per["hint"]), "muted"))
            field = QLineEdit(draft["rolled"])
            field.setProperty(cw.FOCUS, "rolled")
            field.setProperty(cw.STRUCTURE, True)
            field.setPlaceholderText(tr("creation.rolled_example"))
            field.editingFinished.connect(lambda: self.later(rolled=field.text(), assigned={}))
            lay.addWidget(field)
            chips, used = [], set(draft.get("assigned", {}).values())
            for i, n in enumerate(rolled):
                chip = Chip(str(n), i)
                chip.setProperty(cw.FOCUS, "chip%d" % i)
                chip.setEnabled(i not in used)
                chip.setChecked(i == self.picked)
                chip.clicked.connect(lambda _=False, k=i: self._pick(k))
                chips.append(chip)
            if chips:
                lay.addWidget(cw.flow(*chips))
        view = self.session.view("sheet")["ability_table"]
        grid = QGridLayout()
        for col, key in enumerate(("creation.col_stat", "creation.col_typed", "creation.col_race", "creation.col_mod")):
            grid.addWidget(cw.label(tr(key), "muted", False), 0, col)
        for row, a in enumerate(cv.ABILITIES, 1):
            head = (Slot(tr("stat." + a), lambda i, x=a: self.give(x, i)) if rolled and per.get("rolls")
                    else cw.label(tr("stat." + a)))
            spin = self.number(QSpinBox(), 0, lambda v, x=a: self.set_score(x, v), "score_" + a)
            spin.blockSignals(True)
            spin.setRange(1, SCORE_MAX)
            spin.setValue(int(draft["scores"][a]))
            spin.blockSignals(False)
            total = view[a]
            grid.addWidget(head, row, 0)
            spin.setMaximumWidth(int(SCORE_WIDTH * asc.number(self.win.main.session)))
            grid.addWidget(spin, row, 1)
            self.live[a] = cw.label(str(total["current"])), cw.label("%+d" % total["mod"])
            grid.addWidget(self.live[a][0], row, 2)
            grid.addWidget(self.live[a][1], row, 3)
        grid.setColumnStretch(4, 1)
        lay.addLayout(grid)
        return box

    def _pick(self, index):
        self.picked = None if self.picked == index else index
        QTimer.singleShot(0, self, self.refresh)

    def _spin(self, low, high, value, on, focus):
        spin = QSpinBox()
        spin.setRange(low, high)
        return self.number(spin, value, on, focus)

    def _level(self, draft):
        tr = self.tr
        box, lay = cw.frame(tr("creation.level_title"))
        grid = QGridLayout()
        grid.addWidget(cw.label(tr("creation.level")), 0, 0)
        level = self._spin(1, LEVEL_MAX, draft["level"], self.set_level, "level")
        level.setProperty(cw.STRUCTURE, True)             # a level more = a field for its roll more
        grid.addWidget(level, 0, 1)
        row = 1
        for i in range(draft["level"] - 1):
            value = draft["hp_rolls"][i] if i < len(draft["hp_rolls"]) else 0
            grid.addWidget(cw.label(tr("creation.hp_roll", level=i + 2)), row, 0)
            grid.addWidget(self._spin(0, DIE_MAX, value, lambda v, k=i: self.set_roll(k, v), "roll%d" % i), row, 1)
            row += 1
        grid.addWidget(cw.label(tr("creation.training")), row, 0)
        grid.addWidget(self._spin(0, TRAINING_MAX, draft["training"], lambda v: self.later(training=v), "training"),
                       row, 1)
        money = QDoubleSpinBox()
        money.setRange(0, MONEY_MAX)
        money.setDecimals(2)
        unit = self.win.money_name()
        grid.addWidget(cw.label(tr("creation.money", unit=unit) if unit else tr("creation.money_plain")), row + 1, 0)
        grid.addWidget(self.number(money, float(draft["money"]), lambda v: self.later(money=v), "money"), row + 1, 1)
        grid.setColumnStretch(2, 1)
        lay.addLayout(grid)
        if draft["level"] > 1:
            lay.addWidget(cw.flow(cw.button(tr("creation.level_training", n=cr.level_training(draft["level"])),
                                            self.add_level_training, focus="level_training")))
        return box

    def _notes(self, draft):
        tr = self.tr
        box, lay = cw.frame(tr("creation.notes"))
        lay.addWidget(cw.label(tr("creation.legacy_note"), "muted"))
        notes = Notes(draft["notes"], lambda text: self.later(notes=text))
        notes.setProperty(cw.FOCUS, "notes")
        notes.setFixedHeight(notes.fontMetrics().lineSpacing() * (NOTES_ROWS + 1))
        lay.addWidget(notes)
        return box

    def _drafts(self, lay):
        from wp.ui.creation_drafts_view import compare_block
        block = compare_block(self.win)
        if block is not None:
            lay.addWidget(block)


class Notes(QPlainTextEdit):
    """The free notes: the draft takes them when the field is left."""

    def __init__(self, text, on):
        super().__init__()
        self.on = on
        self.setPlainText(text)
        self.setTabChangesFocus(True)

    def focusOutEvent(self, event):
        super().focusOutEvent(event)
        self.on(self.toPlainText())
