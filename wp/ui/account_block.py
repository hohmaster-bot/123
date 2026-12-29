"""Package 68: the lower half of the resources block (RULES/resources.md "Resources from sources").

RerollRows: the rerolls as ordinary resource rows (view "rerolls"; owner Q461: no block of their own, shown only when
the character has some): the name, "left / max", "Use", and "Give back" for a grant restored by hand; the hover says
where it is from and when it comes back. The mechanics are the commands spend_reroll / restore_reroll as before.
AccountBox: the group "Uchyot" under the combat resources: comfort, training, attention, the resources whose place is
"account" and the player's own counters "Name (number)" (-1 / +1, a click on the number types it, the menu edits,
moves and deletes). The final layout is stage 4. No number is computed here; every change is a command.
action_buttons / press_action: the buttons of a resource's actions (pool_action), shared by the resource row, the
Class tab and the Feats tab.
"""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QFrame, QHBoxLayout, QLabel, QLineEdit, QMenu, QPushButton, QSpinBox, QVBoxLayout,
                               QWidget)

from wp.app import limits
from wp.app import number_tips as nt
from wp.app import pool_texts as pt
from wp.i18n import numbers as num
from wp.ui import components as cp
from wp.ui import dialogs
from wp.ui import tube_logic as tl

MANUAL = "manual"
TYPED_MAX = limits.get("counter_max")  # the spin box range of a typed number (an input limit, not a rule)
NUMBERS = ("training", "attention")    # the plain numbers of the group


# ------------------------------------------------------------------ the actions of a resource
def press_action(owner, pid, act, back=False):
    """owner: the resources block or a tab page (.run and .win, or .block.win). A transfer of more than one point asks
    how many; everything else runs at once (a refusal says why)."""
    can = act["possible_back"] if back else act["possible"]
    if act["kind"] != "transfer" or can is None or can <= 1:
        return owner.run("pool_action", pid=pid, action=act["id"], n=1 if act["kind"] == "transfer" else 0, back=back)
    win = getattr(getattr(owner, "block", owner), "win", None)
    if win is None:
        return None
    dlg = owner.dialog = dialogs.AmountDialog(win, win.tr, pt.label(win.tr, act, back), can)
    dlg.amount.setRange(1, int(can))
    dlg.amount.setValue(max(1, min(int(can), int(act["amount"]))))
    dlg.accepted.connect(lambda: owner.run("pool_action", pid=pid, action=act["id"], n=dlg.values()[0], back=back))
    if not win.quiet:
        dlg.open()
    return dlg


def directions(acts):
    """((action, back), ...): one entry per button."""
    return tuple((a, back) for a in acts for back in ((False, True) if a["both_ways"] else (False,)))


def small_button(parent, text, on, key=""):
    b = cp.by_key(QPushButton(text, parent), key)
    b.clicked.connect(lambda _=False: on())
    return b


def clear(lay):
    while lay.count():
        w = lay.takeAt(0).widget()
        if w is not None:
            w.hide()
            w.hide()
            w.setParent(None)
            w.deleteLater()


def rules_menu(owner, tr, win, pid, rows, at=None):
    """What changes the resource by itself in a combat (package 88), each with a tick; {cause: action}."""
    menu = QMenu(at or win)
    menu.setAttribute(Qt.WA_DeleteOnClose)
    acts = rule_actions(menu, owner, tr, pid, rows)
    if not win.quiet and at is not None:
        menu.popup(at.mapToGlobal(at.rect().bottomLeft()))
    owner.menu = menu
    return acts


def rule_actions(menu, owner, tr, pid, rows):
    acts = {}
    for cause, on in rows:
        acts[cause] = menu.addAction(tr("pool.auto." + cause))
        acts[cause].setCheckable(True)
        acts[cause].setChecked(on)
        acts[cause].toggled.connect(lambda v, c=cause: owner.run("set_pool_rule", pid=pid, rule=c, on=v))
    return acts


class RerollRows(QWidget):
    def __init__(self, block):
        super().__init__()
        self.block, self.data, self.widgets = block, None, {}
        self.list = QVBoxLayout(self)
        self.list.setContentsMargins(0, 0, 0, 0)

    def show_rows(self, rows, tr):
        if (rows, tr) != self.data:
            self.data = (rows, tr)
            clear(self.list)
            self.widgets = {}
            for row in rows:
                self.list.addWidget(self._row(row, tr))
        self.setVisible(bool(rows))

    def _row(self, row, tr):
        ref, _src, source, name, left, top, rule = row
        w = QWidget()
        box = QVBoxLayout(w)               # like the other rows: the name and the number, the buttons under them
        box.setContentsMargins(0, 0, 0, 0)
        head, lay = QHBoxLayout(), QHBoxLayout()
        box.addLayout(head)
        box.addLayout(lay)
        text = QLabel(tr("rerolls.resource", name=name))
        text.setObjectName("row_label")
        text.setWordWrap(True)
        value = QLabel(num.of(left, top))
        value.setObjectName("value")
        head.addWidget(text, 1)
        head.addWidget(value)
        use = small_button(w, tr("rerolls.use"), lambda: self.block.run("spend_reroll", ref=ref))
        cp.grey(use, left > 0, "none_left")
        lay.addWidget(use)
        self.widgets[ref] = {"text": text, "value": value, "use": use}
        if rule == MANUAL:
            back = small_button(w, tr("rerolls.restore"), lambda: self.block.run("restore_reroll", ref=ref))
            lay.addWidget(back)
            self.widgets[ref]["restore"] = back
        lay.addStretch(1)
        tip = tr("rerolls.tip", name=name, left=left, max=top, source=source, rule=tr("rerolls.rule." + rule))
        for x in (w, text, value):
            x.setToolTip(tip)
        return w


class CounterDialog(dialogs._Base):
    """A new own counter or the edit of one: the name, the number, the maximum (empty = none)."""

    def __init__(self, parent, tr, name="", value=0, most=None):
        super().__init__(parent, tr("account.counter_title"), tr)
        self.name, self.value, self.most = QLineEdit(name), QSpinBox(), QLineEdit("" if most is None else str(most))
        self.value.setRange(0, TYPED_MAX)
        self.value.setValue(int(value))
        self.most.setPlaceholderText(tr("account.no_max"))
        for key, w in (("name", self.name), ("value", self.value), ("max", self.most)):
            self.form.addRow(tr("account.counter_" + key), w)
        self.setup_size(parent, "counter")

    def params(self):
        """EditError: the maximum is not a number."""
        text = self.most.text().strip()
        most = None
        if text:
            kind, most = tl.parse_edit(text)
            if kind != tl.SET:
                raise tl.EditError(text)
        return {"name": self.name.text().strip(), "value": int(self.value.value()), "max": most}


class AccountBox(QWidget):
    def __init__(self, block):
        super().__init__()
        self.block, self.counters, self.numbers, self.signature, self.menu = block, {}, {}, None, None
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        line = QFrame()                    # the group stands apart from the combat resources
        line.setFrameShape(QFrame.HLine)
        lay.addWidget(line)
        head = QHBoxLayout()
        self.title = QLabel()
        self.title.setObjectName("block_title")
        self.add = small_button(self, "", self.new_counter, "add_counter")
        head.addWidget(self.title, 1)
        head.addWidget(self.add)
        lay.addLayout(head)
        self.rows = QVBoxLayout()          # comfort and the resources of this place (Row widgets of the block)
        lay.addLayout(self.rows)
        line = QHBoxLayout()
        for key in NUMBERS:
            self.numbers[key] = QLabel()
            line.addWidget(self.numbers[key])
        line.addStretch(1)
        lay.addLayout(line)
        self.own = QVBoxLayout()
        lay.addLayout(self.own)

    def show_data(self, view, tr):
        self.title.setText(tr("account.title"))
        self.add.setText(tr("account.add"))
        self.add.setToolTip(tr("account.add_hint"))
        for key, w in self.numbers.items():
            w.setText(tr("account." + key, n=view["account"][key]))
            w.setToolTip(tr("account.training_hint") if key == "training" else nt.tip(
                tr, self.block.session, key, str(view["account"][key]), name=tr("account.attention_name"),
                extra=(tr("account.attention_hint"),)))
        signature = (view["counters"], tr)
        if signature == self.signature:
            return
        self.signature = signature
        clear(self.own)
        self.counters = {}
        for cid, name, value, most in view["counters"]:
            self.own.addWidget(self._counter(tr, cid, name, value, most))

    def _counter(self, tr, cid, name, value, most):
        from wp.ui.resource_row import ClickLabel
        run = self.block.run
        w = QWidget()
        lay = QHBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        text = ClickLabel(tr("account.counter", name=name, value=value if most is None else num.of(value, most)))
        text.setObjectName("over_max" if tl.over_max(value, most) else "")
        text.setWordWrap(True)
        text.setToolTip(tr("account.counter_hint"))
        text.clicked.connect(lambda: self.type_number(cid, name, value, most))
        lay.addWidget(text, 1)
        parts = {"text": text}
        for key, delta in (("minus", -1), ("plus", 1)):
            parts[key] = small_button(w, tr("resources.button." + key),
                                      lambda d=delta: run("change_counter", cid=cid, delta=d))
            lay.addWidget(parts[key])
        parts["more"] = small_button(w, tr("account.more"), lambda: self.open_menu(cid))
        parts["more"].setToolTip(tr("account.more_hint"))
        lay.addWidget(parts["more"])
        self.counters[cid] = parts
        return w

    def open_menu(self, cid):
        """The menu of one counter: edit, up, down, delete; returns {key: action}."""
        tr, run = self.block.tr, self.block.run
        rows = self.block.view["counters"]
        i = [r[0] for r in rows].index(cid)
        _cid, name, value, most = rows[i]
        menu, acts = QMenu(self), {}
        menu.setAttribute(Qt.WA_DeleteOnClose)
        for key, on, enabled in (("edit", lambda: self.edit_counter(cid, name, value, most), True),
                                 ("up", lambda: run("move_counter", cid=cid, by=-1), i > 0),
                                 ("down", lambda: run("move_counter", cid=cid, by=1), i < len(rows) - 1),
                                 ("delete", lambda: run("remove_counter", cid=cid), True)):
            acts[key] = menu.addAction(tr("account." + key))
            acts[key].setEnabled(enabled)
            acts[key].triggered.connect(lambda _=False, f=on: f())
        if not self.block.win.quiet:
            more = self.counters[cid]["more"]
            menu.popup(more.mapToGlobal(more.rect().bottomLeft()))
        self.menu = menu
        return acts

    # -------------------------------------------------------------- dialogs
    def _saved(self, dlg, command, **params):
        try:
            values = dlg.params()
        except tl.EditError as e:
            return self.block.say(self.block.tr(e.key, text=e.text), cp.ERROR)
        return self.block.run(command, **dict(params, **values))

    def new_counter(self):
        dlg = CounterDialog(self.block.win, self.block.tr)
        dlg.accepted.connect(lambda: self._saved(dlg, "add_counter"))
        return self.block._open(dlg)

    def edit_counter(self, cid, name, value, most):
        dlg = CounterDialog(self.block.win, self.block.tr, name, value, most)
        dlg.accepted.connect(lambda: self._saved(dlg, "edit_counter", cid=cid))
        return self.block._open(dlg)

    def type_number(self, cid, name, value, most):
        """The same small editor as a resource: +N, -N or a number."""
        dlg = dialogs.EditPopup(self.block.win, self.block.tr, name, str(value))
        dlg.accepted.connect(lambda: self._typed(cid, dlg.texts()[0]))
        return self.block._open(dlg)

    def _typed(self, cid, text):
        if not text:
            return None
        try:
            kind, n = tl.parse_edit(text)
        except tl.EditError as e:
            return self.block.say(self.block.tr(e.key, text=e.text), cp.ERROR)
        if kind == tl.ADD:
            return self.block.run("change_counter", cid=cid, delta=n)
        return self.block.run("edit_counter", cid=cid, value=n)
