"""Small dialogs of the resources block and the experience strip (package 33). They only collect numbers and text;
the block turns them into Session commands (D25). Every dialog is non-blocking: open() shows it, the accepted signal
runs the block's apply function. In tests (window.quiet) the dialog is built but not shown: the test fills the fields
and calls accept().

EditPopup: the tube value editor ("+N" / "-N" / a number; for HP a second field = temporary HP and, package 74, the
box "no OT for it": ticked = a plain change, not ticked = a loss is an ordinary hit).
AmountDialog: an amount (and optionally a damage type) for Take damage / Heal / Damage to balance.
RollDialog: the hit-die roll of a level-up (spin box, minimum 1).
HpRollsDialog, ChoicesDialog (package 51): the hit-die HP of the levels (G2); the choice of the choice abilities (G3).
Package 35: every dialog takes the size of its content or the size the owner dragged it to, never larger than the
screen (dialog_size.SizedDialog; ids edit / amount / level_up).
"""
from PySide6.QtWidgets import (QAbstractSpinBox, QCheckBox, QDialog, QFormLayout, QLabel, QPushButton,
                               QLineEdit, QSpinBox, QVBoxLayout)

from wp.app.creation_view import list_word
from wp.ui.dialog_size import SizedDialog
from wp.ui import ok_box
from wp.ui import popups


class _Base(SizedDialog, QDialog):
    def __init__(self, parent, title, tr):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.tr_ = tr
        self.form = QFormLayout()
        lay = QVBoxLayout(self)
        lay.addLayout(self.form)
        self.buttons = ok_box.buttons(tr, "apply")
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        lay.addWidget(self.buttons)

    def showEvent(self, e):
        """Package 80: the window opens with the cursor in its first field, its number marked: type and press Enter.
        (Without this the focus was on "OK": the typed number was lost.)"""
        super().showEvent(e)
        for i in range(self.form.count()):
            w = self.form.itemAt(i).widget()
            if isinstance(w, (QAbstractSpinBox, QLineEdit)) and w.isEnabled() and not w.isHidden():
                w.setFocus()
                w.selectAll()
                return


class EditPopup(_Base):
    def __init__(self, parent, tr, title, current_text, with_temp=False, temp_text=""):
        super().__init__(parent, title, tr)
        self.hint = QLabel(tr("resources.edit_hint_hp" if with_temp else "resources.edit_hint"))
        self.hint.setObjectName("muted")
        self.hint.setWordWrap(True)
        self.form.addRow(self.hint)
        self.value = QLineEdit()
        self.value.setPlaceholderText(current_text)
        self.form.addRow(tr("resources.edit_value"), self.value)
        self.temp = self.plain = None
        if with_temp:
            self.temp = QLineEdit()
            self.temp.setPlaceholderText(temp_text)
            self.form.addRow(tr("resources.edit_temp"), self.temp)
            self.plain = QCheckBox(tr("resources.edit_plain"))
            self.plain.setChecked(True)
            self.plain.setToolTip(tr("resources.edit_plain_tip"))
            self.form.addRow(self.plain)
        self.setup_size(parent, "edit")

    def texts(self):
        return self.value.text().strip(), (self.temp.text().strip() if self.temp is not None else "")

    def as_hit(self):
        """Package 74 (Q507): the box is not ticked: an HP loss is an ordinary hit of that number."""
        return self.plain is not None and not self.plain.isChecked()


class AmountDialog(_Base):
    """An amount (and a damage type). types: ids (label tr("damage.<id>")) or (id, label) pairs (package 62: the
    ability damage / drain groups); with_note: the optional text "what did it" (kept with an ability drain)."""

    def __init__(self, parent, tr, title, maximum, types=(), with_note=False):
        super().__init__(parent, title, tr)
        self.amount = QSpinBox()
        self.amount.setRange(0, int(maximum))
        self.form.addRow(tr("resources.amount"), self.amount)
        self.kind = None
        if types:
            self.kind = popups.Combo()
            for t in types:
                tid, label = t if isinstance(t, (tuple, list)) else (t, tr("damage." + t))
                self.kind.addItem(label, tid)
            self.form.addRow(tr("resources.damage_type"), self.kind)
        self.note = None
        if with_note:
            self.note = QLineEdit()
            self.note.setPlaceholderText(tr("ability_hit.note_hint"))
            self.form.addRow(tr("ability_hit.note"), self.note)
        self.setup_size(parent, "amount")

    def values(self):
        return int(self.amount.value()), (self.kind.currentData() if self.kind is not None else None)

    def note_text(self):
        return self.note.text().strip() if self.note is not None else ""

    def choose(self, tid):
        """Select the type `tid` (tests and the Abilities tab buttons)."""
        if self.kind is not None:
            i = self.kind.findData(tid)
            if i >= 0:
                self.kind.setCurrentIndex(i)


class RollDialog(_Base):
    """A new level: the die of the HP (typed, or thrown like every other throw: throw(self)), and the training of the level, ticked."""

    def __init__(self, parent, tr, maximum, gain=0, throw=None):
        super().__init__(parent, tr("levelup.title"), tr)
        self.roll = QSpinBox()
        self.roll.setRange(1, int(maximum))
        self.roll.setValue(1)
        self.form.addRow(tr("levelup.roll_of", die=int(maximum)), self.roll)
        self.throw = QPushButton(tr("levelup.throw", die=int(maximum)))
        self.throw.setAutoDefault(False)
        self.throw.setToolTip(tr("levelup.throw_tip"))
        self.throw.clicked.connect(lambda _=False: throw(self))
        self.throw.setVisible(throw is not None)
        self.form.addRow("", self.throw)
        self.train = QCheckBox(tr("levelup.train", n=gain))
        self.train.setChecked(True)
        self.train.setVisible(bool(gain))
        self.form.addRow(self.train)
        self.setup_size(parent, "level_up")

    def value(self):
        return int(self.roll.value())

    def came(self, total):
        """The result of the throw, read in the chat, writes itself."""
        self.roll.setValue(int(total))


class HpRollsDialog(_Base):
    """Package 51 (G2): the hit-die HP of every level (experience view hp_rolls, hit_die). The level 1 roll is a field
    while the character is level 1; later every roll is edited only in the editor mode. OK runs set_hp_roll for each
    changed level (journal, undo)."""

    def __init__(self, parent, tr, rolls, die, editable):
        super().__init__(parent, tr("hp_rolls.title"), tr)
        self.rolls, self.spins = tuple(rolls), []
        note = QLabel(tr("hp_rolls.hint", die=die))
        note.setObjectName("muted")
        note.setWordWrap(True)
        self.form.addRow(note)
        for i, v in enumerate(self.rolls):
            s = QSpinBox()
            s.setRange(1, max(1, int(die)))
            s.setValue(max(1, min(int(v), max(1, int(die)))))
            s.setEnabled(bool(editable(i + 1)))
            self.form.addRow(tr("hp_rolls.level", level=i + 1), s)
            self.spins.append(s)
        self.setup_size(parent, "hp_rolls")

    def changed(self):
        """((level, value), ...) of the edited rolls."""
        return tuple((i + 1, int(s.value())) for i, s in enumerate(self.spins)
                     if s.isEnabled() and int(s.value()) != int(self.rolls[i]))


def open_hp_rolls(win):
    s = win.session
    if s.character is None:
        return None
    xp = s.view("training")["experience"]
    editor = bool(getattr(s, "editor_mode", False))
    dlg = HpRollsDialog(win, win.tr, xp["hp_rolls"], xp["hit_die"],
                        lambda level: editor or (level == 1 and int(xp["level"]) == 1))
    dlg.accepted.connect(lambda: apply_hp_rolls(win, dlg))
    win.hp_dialog = dlg
    if not win.quiet:
        dlg.open()
    return dlg


def apply_hp_rolls(win, dlg):
    r = None
    for level, value in dlg.changed():
        r = win.session.dispatch("set_hp_roll", level=level, value=value)
        if not r.ok:
            win.refusal(r)
            return r
    return r


class ChoicesDialog(_Base):
    """Package 51 (G3): the abilities that ask a choice (view "choices": a skill, a stat; race and class abilities
    alike): one list per ability; OK runs set_ability_choice for each changed pick (journal, undo). focus = the ability
    the dialog was opened for (the Feats / Race tab button, a catalog Add): only that one is shown."""

    def __init__(self, parent, tr, rows, own=()):
        super().__init__(parent, tr("choices.title"), tr)
        self.rows, self.combos = tuple(rows), {}
        if not self.rows:
            self.form.addRow(QLabel(tr("choices.none")))
        for fid, title, kind, choice, options in self.rows:
            c = popups.Combo()
            c.addItem(tr("choices.not_chosen"), "")
            for value, label in options:
                c.addItem(tr("stat." + label) if kind == "stat" else tr(list_word(label)) if kind == "list" else label if kind in ("weapon", "held", "group") else _skill_label(tr, label), value)   # p62: no ids
            i = c.findData(choice)
            c.setCurrentIndex(max(0, i))
            if fid in own:                     # package 88: or a word of the player
                c.setEditable(True)
                c.setToolTip(tr("choices.own_tip"))
            self.form.addRow("%s (%s)" % (title, tr("choices.kind." + kind)), c)
            self.combos[fid] = c
        self.setup_size(parent, "choices")

    def changed(self):
        return tuple((fid, chosen_word(self.combos[fid])) for fid, _t, _k, choice, _o in self.rows
                     if chosen_word(self.combos[fid]) != (choice or ""))


def chosen_word(c):
    """The value of the line, or the words typed into an editable list."""
    text = c.currentText().strip()
    i = c.findText(text)
    return text if c.isEditable() and i < 0 else c.itemData(i if c.isEditable() else c.currentIndex()) or ""


def _skill_label(tr, name):
    from wp.ui.tab_logic import skill_name
    return skill_name(tr, name)


def _grouped(session, row):
    """A row whose choice is a weapon group says the names of the groups (queue task 65)."""
    from wp.app import mastery_data
    fid, title, kind, choice, options = row
    return (fid, title, kind, choice, tuple((v, mastery_data.group_name(session, v)) for v, _label in options)) if kind == "group" else row


def open_choices(win, focus=""):
    s = win.session
    if s.character is None:
        return None
    view = s.view("choices")
    rows = [_grouped(s, r) for r in view["choices"] if not focus or r[0] == focus]
    dlg = ChoicesDialog(win, win.tr, rows, view["own"])
    dlg.accepted.connect(lambda: apply_choices(win, dlg))
    win.choices_dialog = dlg
    if not win.quiet:
        dlg.open()
    return dlg


def apply_choices(win, dlg):
    r = None
    for fid, value in dlg.changed():
        r = win.session.dispatch("set_ability_choice", fid=fid, value=value)
        if not r.ok:
            win.refusal(r)
            return r
    return r
