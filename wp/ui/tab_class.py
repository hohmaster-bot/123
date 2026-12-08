"""Package 52 Part 3 (owner): the Class tab, trimmed. It shows only: the class record (name, level, mana, BAB, base
saves, caster type), each number with its source (the class name: D-SRC, Sources), the professionalism number, the
tower "X of Y used", and the player's OWN abilities with the button "Add own ability" (owner: "Class abilities are
NOT built by us: the player creates his own"). An own ability is a permanent effect (the effect editor), an on / off
buff (its own status: switched on the statuses panel; the effects of that status) or an active (a panel button,
use_active, with the charges and the live number on hover). Every change is a command (add_own_ability, the short
form feats_own, the effect editor): journal, undo, saved with the character.
"""
from PySide6.QtWidgets import (QComboBox, QDialog, QDialogButtonBox, QFormLayout, QLineEdit, QPlainTextEdit,
                               QSpinBox, QVBoxLayout)

from wp.app import gear_data as cc
from wp.ui import gear_logic as gl
from wp.ui.tab_pages import Page

CHARGES_MAX = 1000                     # the spin box range (an input limit, not a rule)


def class_lines(tr, s):
    """The lines of the class record: (text) each with its source."""
    ch = s.character
    v = s.view("class")
    head = v["class"]
    rec = cc.class_record(s)
    if not head or rec is None:
        return [tr("class_tab.no_class")]
    src = head.get("name") or head.get("id")
    nums, caster = rec
    out = [tr("class_tab.record", name=src, level=ch.level)]
    out += [tr("class_tab.number", label=tr("class_tab.n." + k), value=val, source=src) for k, val in nums]
    out.append(tr("class_tab.number", label=tr("class_tab.n.caster"),
                  value=tr("class_tab.caster." + (caster or "none")), source=src))
    out.append(tr("class_tab.professionalism", n=v["professionalism"]))
    gear = s.view("items")["gear"]
    out.append(gl.counter(tr, "gear.tower_counter", *gear["tower"]))
    return out


class OwnAbilityDialog(QDialog):
    """The form of a new own ability: name, text, kind (permanent / on-off / active), charges and their recharge, a
    number shown on the hover of the active (a name and a formula)."""

    def __init__(self, win, tr):
        super().__init__(win)
        self.setWindowTitle(tr("class_tab.own_title"))
        lay = QVBoxLayout(self)
        form = QFormLayout()
        self.title, self.text = QLineEdit(), QPlainTextEdit()
        self.mode, self.recharge = QComboBox(), QComboBox()
        for m in cc.MODES:
            self.mode.addItem(tr("class_tab.mode." + m), m)
        for r in cc.RECHARGES:
            self.recharge.addItem(tr("class_tab.recharge." + r), r)
        self.charges = QSpinBox()
        self.charges.setRange(0, CHARGES_MAX)
        self.number_name, self.number_formula = QLineEdit(), QLineEdit()
        for key, w in (("name", self.title), ("text", self.text), ("mode", self.mode), ("charges", self.charges),
                       ("recharge", self.recharge), ("number_name", self.number_name),
                       ("number_formula", self.number_formula)):
            form.addRow(tr("class_tab.own." + key), w)
        lay.addLayout(form)
        box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        box.accepted.connect(self.accept)
        box.rejected.connect(self.reject)
        lay.addWidget(box)

    def params(self):
        return {"title": self.title.text().strip(), "text": self.text.toPlainText(), "mode": self.mode.currentData(),
                "charges_max": self.charges.value(), "recharge": self.recharge.currentData(),
                "number_name": self.number_name.text().strip(), "number_formula": self.number_formula.text().strip()}


class ClassPage(Page):
    TAB = "class"
    COLS = ("name", "mode", "charges")
    ACTIONS = ("add_own", "own_edit", "effects")

    def show_data(self, tr, s):
        self.summary.setText("\n".join(class_lines(tr, s)))
        own = [f for f in s.character.feats if f.source == cc.OWN]
        rows = [(f.fid,) for f in own]
        self.fill(rows, [(f.title or f.fid, tr("class_tab.mode." + self.mode_of(f)),
                          "" if f.usage is None else "%d/%d" % (f.usage.charges_current, f.usage.charges_max))
                         for f in own])
        for r, f in enumerate(own):
            self.table.item(r, 0).setToolTip(f.text)
        self.buttons["add_own"].setEnabled(True)

    @staticmethod
    def mode_of(f):
        if f.actives:
            return "active"
        return "toggle" if any(b.startswith("statuses:") for b in f.brought) else "permanent"

    def feat(self, fid):
        return next((f for f in self.session.character.feats if f.fid == fid), None)

    def act(self, key):
        win = self.block.win
        if key == "add_own":
            if win is None:
                return None
            dlg = OwnAbilityDialog(win, self._tr)
            self.own_dialog = dlg
            dlg.accepted.connect(lambda: self.run("add_own_ability", **dlg.params()))
            if not win.quiet:
                dlg.open()
            return dlg
        row = self.selected()
        f = self.feat(row[0]) if row is not None else None
        if f is None or win is None:
            return None
        if key == "own_edit":
            from wp.ui.form_dialog import open_form
            return open_form(win, "feats_own", f.fid, title=self._tr("tabs_page.edit_record"))
        status = next((b.split(":", 1)[1] for b in f.brought if b.startswith("statuses:")), "")
        return self.open_effects("statuses", status) if status else self.open_effects("feats", f.fid)
