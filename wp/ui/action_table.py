"""The one table of things to do (package 86 T): what, the choice in the row, what it gives or costs NOW, have, limit,
the button. The tab "Training" (purchases, catalog trainings, the exchanges that give training) and the tabs
"Downtime", "Injuries" and "Base" (the actions of wp/app/actions.py) are this table; a row that cannot be done now is
grey with its reason in the hover. Every press is a Session command (D25)."""
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (QCheckBox, QComboBox, QHBoxLayout, QPushButton, QSpinBox, QTableWidget, QTableWidgetItem,
                               QWidget)

from wp.app import actions
from wp.ui import components as cp
from wp.ui.flow_layout import fill_width, fit_columns

SPIN_SIGNS = 10                         # width of the "how many" field, in signs (UI)
MOST = 1000                             # the upper end of a "how many" field (UI; the command checks the rest)


class Row:
    """One line. key: the id; cells: the texts of the columns but the button; choice: a widget or None; press: what
    the button runs (None = no button); why: the reason it cannot be done now ("" = it can)."""

    def __init__(self, key, cells, choice=None, press=None, label="", why="", tip="", warn=(), head=False):
        self.key, self.cells, self.choice, self.press = key, cells, choice, press
        self.label, self.why, self.tip, self.warn, self.head = label, why, tip, tuple(warn), head


class ActionTable(QTableWidget):
    def __init__(self, columns):
        super().__init__(0, columns)
        self.verticalHeader().setVisible(False)
        self.setSelectionBehavior(QTableWidget.SelectRows)
        self.setSelectionMode(QTableWidget.SingleSelection)
        self.keys, self.buttons = [], {}

    def fill(self, rows, headers, muted, warn):
        keep = self.keys[self.currentRow()] if 0 <= self.currentRow() < len(self.keys) else None
        self.clearSpans()
        self.setRowCount(0)
        self.setRowCount(len(rows))
        self.setHorizontalHeaderLabels(headers)
        self.keys, self.buttons = [r.key for r in rows], {}
        last = self.columnCount() - 1
        for i, row in enumerate(rows):
            for c, text in enumerate(row.cells[:self.columnCount()]):
                it = QTableWidgetItem(str(text))
                it.setFlags(Qt.ItemIsEnabled if row.head else it.flags() & ~Qt.ItemIsEditable)
                if row.why and c != last:
                    it.setForeground(QColor(muted))
                if c in row.warn:
                    it.setForeground(QColor(warn))
                tip = "\n".join(x for x in (row.why, row.tip) if x)
                if tip:
                    it.setToolTip(tip)
                self.setItem(i, c, it)
            if row.head:
                font = self.item(i, 0).font()
                font.setBold(True)
                self.item(i, 0).setFont(font)
                self.setSpan(i, 0, 1, self.columnCount())
                continue
            if row.choice is not None:
                self.setCellWidget(i, 1, row.choice)
            if row.press is not None:
                b = cp.by_key(QPushButton(row.label), "buy")
                b.setText(row.label)
                b.setObjectName("small")
                b.setEnabled(not row.why)
                b.setToolTip(row.why or row.tip)
                b.clicked.connect(lambda _=False, f=row.press: f())
                self.setCellWidget(i, last, b)
                self.buttons[row.key] = b
        if keep in self.keys:
            self.selectRow(self.keys.index(keep))
        fit_columns(self)
        fill_width(self)


class ActionChoice(QWidget):
    """The fields of one action of the downtime: how many, which injury, the tick "craft only"."""

    def __init__(self, act, values, tr, session, on_change):
        super().__init__()
        self.act, self.values = act, values
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        for name in act["fields"]:
            if name == "injury":
                box = QComboBox()
                for j in session.character.injuries:
                    box.addItem(j.name or j.jid, j.jid)
                box.setCurrentIndex(max(0, box.findData(values.get("injury"))))
                values["injury"] = box.currentData()
                box.activated.connect(lambda _=0, b=box: self.put("injury", b.currentData(), on_change))
                lay.addWidget(box)
            elif name == "n":
                spin = QSpinBox()
                spin.setRange(1, MOST)
                spin.setValue(int(values.get("n") or 1))
                spin.setMaximumWidth(spin.fontMetrics().averageCharWidth() * SPIN_SIGNS)
                spin.setToolTip(tr("downtime.n"))
                spin.setKeyboardTracking(False)
                spin.valueChanged.connect(lambda v: self.put("n", v, on_change))
                lay.addWidget(spin)
            elif name == "craft":
                tick = QCheckBox(tr("downtime.craft"))
                tick.setChecked(bool(values.get("craft")))
                tick.toggled.connect(lambda v: self.put("craft", v, on_change))
                lay.addWidget(tick)
        lay.addStretch(1)

    def put(self, key, value, on_change):
        if self.values.get(key) != value:
            self.values[key] = value
            on_change()


ACTION_COLS = ("what", "choice", "gives", "do")


def headers(tr):
    return [tr("downtime.col." + c) for c in ACTION_COLS]


def gives_text(tr, got, info, refusal, win):
    """What a press would give now, in words; the reason when it cannot be done."""
    if refusal is not None:
        return ""
    from wp.ui.purchase_dialog import deltas_text
    parts = [deltas_text(tr, got)]
    if "quests" in info:
        parts.append(tr("downtime.quests", n=info["quests"]))
    if "rl" in info:
        parts.append(tr("downtime.rl", n=info["rl"]))
    return ", ".join(p for p in parts if p)


def reason(tr, win, refusal):
    from wp.i18n import i18n
    from wp.ui.purchase_dialog import refusal_text
    return refusal_text(win, tr, win.lang() if win is not None else i18n.BASE, refusal) if refusal is not None else ""


def action_rows(tr, s, win, where, values, run, redraw):
    """The rows of the actions a tab shows. values: {action id: {field: value}} kept by the tab; run(command, params,
    action id) presses; redraw() after a choice."""
    out = []
    for act in actions.of(where):
        mine = values.setdefault(act["id"], {})
        choice = ActionChoice(act, mine, tr, s, redraw) if act["fields"] else None
        got, info, refusal = actions.preview(s, act, mine)
        out.append(Row(act["id"], [tr("downtime.act." + act["id"]), "", gives_text(tr, got, info, refusal, win), ""],
                       choice, lambda a=act, v=mine: run(a["cmd"], actions.params(a, v), a["id"]), tr("downtime.do"),
                       reason(tr, win, refusal)))
    return out


class ActionPanel(QWidget):
    """The actions of one "where" as a small table for another tab (injuries, base)."""

    def __init__(self, page, where):
        super().__init__()
        self.page, self.where, self.values = page, where, {}
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.table = ActionTable(len(ACTION_COLS))
        lay.addWidget(self.table)

    def show_data(self, tr, s):
        win = self.page.block.win
        muted = muted_color(s, win)
        rows = action_rows(tr, s, win, self.where, self.values, self.run, lambda: self.show_data(tr, s))
        self.table.fill(rows, headers(tr), muted,
                        cp.warning_color(s, win))
        from wp.ui.tab_pages import fit_height
        fit_height(self.table, len(rows))

    def run(self, command, params, _aid):
        return run_command(self.page, command, params)


def muted_color(session, win):
    from wp.theme import qss
    theme = win.theme() if win is not None else session.theme()
    return qss.all_colors(theme, qss.fallback_of(theme))["muted"]


def run_command(page, command, params):
    """One press: the command; the end of a mission shows its window, as from the combat block."""
    r = page.run(command, **params)
    if command == "end_mission" and r is not None and r.ok and page.block.win is not None:
        from wp.ui import mission_window
        mission_window.show_result(page.block.win, r.info, page.window())
    return r
