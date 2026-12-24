"""The card "Professionalism" of the class tab (package 86 W, the owner's correction of 2026-12-24): shown from the
first professionalism of a class that has its own; made of parts that are data (wp/app/data/prof_card.json), each
from a level; what the next level brings stands below in grey. The wizard's tower is a section of this card."""
import io
import json
import os
from dataclasses import replace

from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFormLayout, QHBoxLayout,
                               QInputDialog, QLabel, QPushButton, QVBoxLayout, QWidget)

from wp.app import ui_data
from wp.model import classes as klass
from wp.model import class_view
from wp.model import derived_view as dv
from wp.model import gear_view as gv
from wp.model import tower as tw
from wp.model.character import Item
from wp.rules_data import rules as rd
from wp.ui import account_block as ab

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app", "data", "prof_card.json")
with io.open(DATA, encoding="utf-8") as _f:
    CLASSES = json.load(_f)["classes"]
FROM_PROFESSIONALISM = "professionalism"       # the source of a spell taken for free
BONUS_TAG = "tower"
CUSTOM = ""


def parts_of(ch):
    """The parts of the character's class; () = no card."""
    if ch is None or ch.professionalism < 1 or not klass.own_professionalism(ch):
        return ()
    return tuple(CLASSES.get(ch.class_id, ()))


def _feat(ch, fid):
    return next((f for f in ch.feats if f.fid == fid or f.fid.startswith(fid + "_") and f.fid[len(fid) + 1:].isdigit()),
                None)


def _entry_name(session, fid):
    e = ui_data.catalog_entry(session, "class_abilities", fid) or {}
    return str(e.get("name") or fid), str(e.get("text") or "")


def bonus_entries(session):
    """The bonuses of the catalog (the items with the tag "tower"), in the order of the file."""
    from wp.catalog import store as cs
    return [dict(e) for e, _layer in cs.merged(session.catalog("items")) if BONUS_TAG in (e.get("tags") or ())]


class ProfCard(QWidget):
    def __init__(self, page):
        super().__init__()
        self.page, self.buttons, self.lines = page, {}, []
        self.box = QVBoxLayout(self)
        self.box.setContentsMargins(0, 0, 0, 0)

    def label(self, text, muted=False, title=False, tip=""):
        out = QLabel(text)
        out.setWordWrap(True)
        if muted or title:
            out.setObjectName("muted" if muted else "block_title")
        out.setToolTip(tip)
        self.lines.append(text)
        return out

    def button(self, key, text, press, enabled=True, tip=""):
        b = QPushButton(text)
        b.setObjectName("small")
        b.setEnabled(enabled)
        b.setToolTip(tip)
        b.clicked.connect(lambda _=False, f=press: f())
        self.buttons[key] = b
        return b

    def row(self, *widgets):
        line = QWidget()
        lay = QHBoxLayout(line)
        lay.setContentsMargins(0, 0, 0, 0)
        for i, w in enumerate(widgets):
            lay.addWidget(w, 1 if i == 0 else 0)
        self.box.addWidget(line)
        return line

    def show_data(self, tr, s):
        ab.clear(self.box)
        self.buttons, self.lines, self.tr, self.session = {}, [], tr, s
        ch = s.character
        parts = parts_of(ch)
        self.setVisible(bool(parts))
        if not parts:
            return
        n = ch.professionalism
        self.box.addWidget(self.label(tr("prof.title", n=n), title=True))
        for p in parts:
            if p["level"] <= n:
                getattr(self, "_" + p["kind"])(p, ch, n)
        later = [self._name(p, ch) for p in parts if p["level"] == n + 1]
        grows = [tr("prof.next.spell", n=n + 1) for p in parts if p["kind"] == "spell"]
        grows += [tr("prof.next.tower", n=gv.tower_max(replace(ch, professionalism=n + 1))) for p in parts
                  if p["kind"] == "tower" and p["level"] <= n]
        if later or grows:
            self.box.addWidget(self.label(tr("prof.next", n=n + 1, what="; ".join(later + grows)), muted=True))

    def _name(self, p, ch):
        if p["kind"] in ("text", "tower"):
            return _entry_name(self.session, p["feat"])[0]
        if p["kind"] == "number":
            return self.tr(p["text"], n="+1")
        return self.tr(p.get("text", "prof.title"), n=ch.professionalism + 1)

    # ------------------------------------------------------------ the kinds of parts
    def _text(self, p, ch, n):
        name, text = _entry_name(self.session, p["feat"])
        self.box.addWidget(self.label(name, tip=text))

    def _words(self, p, ch, n):
        self.box.addWidget(self.label(self.tr(p["text"], n=n)))

    def _number(self, p, ch, n):
        value = next((v for fid, nid, _n, v, _f, _no in class_view.numbers(ch) if nid == p["number"]), None)
        if value is not None:
            self.box.addWidget(self.label(self.tr(p["text"], n=value)))

    def _active(self, p, ch, n):
        f = _feat(ch, p["feat"])
        a = None if f is None else next((a for a in f.actives if a.aid == p["active"]), None)
        name, text = _entry_name(self.session, p["feat"])
        if a is None:
            self.box.addWidget(self.label(name, tip=text))
            return
        self.row(self.label(name, tip=text), self.button(
            "active:" + a.aid, self.tr("prof.use"), lambda: self.page.run("use_active", fid=f.fid, aid=a.aid),
            tip=a.text))

    def _spell(self, p, ch, n):
        taken = sum(1 for sp in ch.spells if sp.source == FROM_PROFESSIONALISM)
        self.row(self.label(self.tr(p["text"], n=n) + " " + self.tr("prof.chosen", taken=taken, most=n)),
                 self.button("spell", self.tr("prof.choose"), self.choose_spell, taken < n))

    def _tower(self, p, ch, n):
        used, most = gv.tower_used(ch), gv.tower_max(ch)
        _name, text = _entry_name(self.session, p["feat"])
        self.box.addWidget(self.label(_name, title=True, tip=text))
        self.row(self.label(self.tr("prof.tower.slots", used=used, most=most)),
                 self.button("add", self.tr("prof.tower.add"), self.add_bonus))
        inside = QCheckBox(self.tr("prof.tower.inside"))
        inside.setChecked(tw.inside(ch))
        inside.toggled.connect(lambda on: self.page.run("tower_switch", on=on, name=self.tr("prof.tower.status")))
        self.buttons["inside"] = inside
        self.box.addWidget(inside)
        most_mana = int(rd.const("tower.bonus_mana", ch))
        for it in tw.bonuses(ch):
            entry = ui_data.catalog_entry(self.session, "items", it.iid) or {}
            short = it.name.split(": ", 1)[-1].rsplit(" (", 1)[0]
            state = self.tr("prof.tower.mana", put=most_mana - it.mana_missing, all=most_mana) if it.mana_missing \
                else self.tr("prof.tower.done" if tw.inside(ch) else "prof.tower.away")
            tip = str(entry.get("text") or it.text or "")
            line = [self.label("%s - %s %s" % (short, self.tr("prof.tower.cost", n=it.base_slot_cost), state), tip=tip)]
            if it.mana_missing:
                line.append(self.button("pour:" + it.iid, self.tr("prof.tower.pour"),
                                        lambda i=it.iid: self.pour(i), dv.mana_pool(ch).current > 0,
                                        "" if dv.mana_pool(ch).current > 0 else self.tr("reason.no_mana_pour")))
            line.append(self.button("set:" + it.iid, self.tr("prof.tower.by_hand"), lambda i=it.iid: self.by_hand(i)))
            if it.iid.startswith("volsh_tower_library"):
                line.append(self.button("know:" + it.iid, self.tr("prof.tower.knowledge"),
                                        lambda i=it.iid: self.knowledge(i)))
            line.append(self.button("remove:" + it.iid, self.tr("prof.tower.remove"),
                                    lambda i=it.iid: self.page.run("tower_remove", iid=i)))
            self.row(*line)

    # ------------------------------------------------------------ the windows of the card
    def _open(self, dlg):
        self.dialog = dlg
        if not self.page.block.win.quiet:
            dlg.open()
        return dlg

    def choose_spell(self):
        from wp.ui.purchase_dialog import open_purchase
        dlg = open_purchase(self.page.block.win, "learn_spell")
        if dlg is not None:
            if "source" in dlg.widgets:
                dlg.set_text("source", FROM_PROFESSIONALISM)
            top = klass.max_circle(self.session.character)
            if top is not None and "circle" in dlg.widgets:
                dlg.set_text("circle", str(top))
        return dlg

    def add_bonus(self):
        dlg = QInputDialog(self.page.block.win)
        dlg.setWindowTitle(self.tr("prof.tower.add"))
        dlg.setLabelText(self.tr("prof.tower.which"))
        entries = bonus_entries(self.session)
        names = {("%s (%d)" % (str(e["name"]).split(": ", 1)[-1].rsplit(" (", 1)[0], e.get("base_slot_cost", 0))): e
                 for e in entries}
        own = self.tr("prof.tower.own")
        dlg.setComboBoxItems(list(names) + [own])
        dlg.accepted.connect(lambda: self.add_own() if dlg.textValue() == own else self.add(names[dlg.textValue()]))
        return self._open(dlg)

    def add(self, entry):
        """A bonus of the catalog: its record as a tower bonus (the command asks for the free slots)."""
        from wp.catalog import convert
        record = convert.item_from_entry(entry, entry["id"])
        return self.page.run("tower_add", record=record, force=self.session.editor_mode)

    def add_own(self):
        dlg = QDialog(self.page.block.win)
        dlg.setWindowTitle(self.tr("prof.tower.own"))
        form = QFormLayout()
        from PySide6.QtWidgets import QLineEdit, QSpinBox
        name, cost, text = QLineEdit(), QSpinBox(), QLineEdit()
        cost.setRange(1, max(1, gv.tower_max(self.session.character)))
        form.addRow(self.tr("prof.tower.name"), name)
        form.addRow(self.tr("prof.tower.slot_count"), cost)
        form.addRow(self.tr("prof.tower.text"), text)
        lay = QVBoxLayout(dlg)
        lay.addLayout(form)
        box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        box.accepted.connect(dlg.accept)
        box.rejected.connect(dlg.reject)
        lay.addWidget(box)
        dlg.name_edit, dlg.cost_edit, dlg.text_edit = name, cost, text

        def save():
            if name.text().strip():
                self.page.run("tower_add", force=self.session.editor_mode, record=Item(
                    iid="", name=name.text().strip(), kind="misc", text=text.text().strip(),
                    base_slot_cost=cost.value()))
        dlg.accepted.connect(save)
        return self._open(dlg)

    def pour(self, iid):
        ch = self.session.character
        it = next(x for x in ch.items if x.iid == iid)
        most = min(it.mana_missing, max(0, dv.mana_pool(ch).current))
        dlg = QInputDialog(self.page.block.win)
        dlg.setWindowTitle(self.tr("prof.tower.pour"))
        dlg.setInputMode(QInputDialog.IntInput)
        dlg.setLabelText(self.tr("prof.tower.how_much"))
        dlg.setIntRange(1, max(1, most))
        dlg.setIntValue(most)
        dlg.accepted.connect(lambda: self.page.run("tower_pour", iid=iid, mana=dlg.intValue()))
        return self._open(dlg)

    def by_hand(self, iid):
        ch = self.session.character
        it = next(x for x in ch.items if x.iid == iid)
        most = int(rd.const("tower.bonus_mana", ch))
        dlg = QInputDialog(self.page.block.win)
        dlg.setWindowTitle(self.tr("prof.tower.by_hand"))
        dlg.setInputMode(QInputDialog.IntInput)
        dlg.setLabelText(self.tr("prof.tower.put", all=most))
        dlg.setIntRange(0, most)
        dlg.setIntValue(most - it.mana_missing)
        dlg.accepted.connect(lambda: self.page.run("tower_set", iid=iid, missing=most - dlg.intValue()))
        return self._open(dlg)

    def knowledge(self, iid):
        from wp.catalog import store as cs
        skills = [(e["id"], str(e.get("name") or e["id"])) for e, _l in cs.merged(self.session.catalog("skills"))
                  if str(e["id"]).startswith("know_")]
        it = next(x for x in self.session.character.items if x.iid == iid)
        have = [e.target.split(":", 1)[1] for e in it.effects_off]
        dlg = QDialog(self.page.block.win)
        dlg.setWindowTitle(self.tr("prof.tower.knowledge"))
        lay = QVBoxLayout(dlg)
        boxes = []
        for i in range(int(rd.const("tower.library_skills", self.session.character))):
            box = QComboBox()
            for sid, name in skills:
                box.addItem(name, sid)
            box.setCurrentIndex(box.findData(have[i]) if i < len(have) else i)
            boxes.append(box)
            lay.addWidget(box)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(dlg.accept)
        buttons.rejected.connect(dlg.reject)
        lay.addWidget(buttons)
        dlg.boxes = boxes
        dlg.accepted.connect(lambda: self.page.run("tower_knowledge", iid=iid,
                                                   skills=[b.currentData() for b in boxes]))
        return self._open(dlg)
