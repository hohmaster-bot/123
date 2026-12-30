"""The card "Professionalism" of the class tab (package 86 W, the owner's correction of 2026-12-24): shown from the
first professionalism of a class that has its own; made of parts that are data (wp/app/data/prof_card.json), each
from a level; what the next level brings stands below in grey. The wizard's tower is a section of this card."""
from PySide6.QtWidgets import (QCheckBox, QDialog, QFormLayout, QHBoxLayout,
                               QInputDialog, QLabel, QPushButton, QVBoxLayout, QWidget)

from wp.app import prof_view as pv
from wp.ui import account_block as ab
from wp.ui.flow_layout import FlowLayout
from wp.ui import ok_box
from wp.ui import popups

parts_of, bonus_entries = pv.parts_of, pv.bonus_entries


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
        grows += [tr("prof.next.tower", n=pv.tower_next(ch)) for p in parts
                  if p["kind"] == "tower" and p["level"] <= n]
        if later or grows:
            self.box.addWidget(self.label(tr("prof.next", n=n + 1, what="; ".join(later + grows)), muted=True))

    def _name(self, p, ch):
        if p["kind"] in ("text", "tower", "modes"):
            return pv.entry_name(self.session, p["feat"])[0]
        if p["kind"] == "number":
            return self.tr(p["text"], n="+1")
        return self.tr(p.get("text", "prof.title"), n=ch.professionalism + 1)

    # ------------------------------------------------------------ the kinds of parts
    def _text(self, p, ch, n):
        name, text = pv.entry_name(self.session, p["feat"])
        self.box.addWidget(self.label(name, tip=text))

    def _words(self, p, ch, n):
        self.box.addWidget(self.label(self.tr(p["text"], n=n)))

    def _number(self, p, ch, n):
        value = pv.number(ch, p["number"])
        if value is not None:
            self.box.addWidget(self.label(self.tr(p["text"], n=value)))

    def _active(self, p, ch, n):
        got = pv.active(ch, p)
        name, text = pv.entry_name(self.session, p["feat"])
        if got is None:
            self.box.addWidget(self.label(name, tip=text))
            return
        fid, aid, tip = got
        self.row(self.label(name, tip=text), self.button(
            "active:" + aid, self.tr("prof.use"), lambda: self.page.run("use_active", fid=fid, aid=aid), tip=tip))

    def _factory(self, p, ch, n):
        """The thing or the bonus made without a cost (package 89B)."""
        name, text = pv.entry_name(self.session, p["feat"])
        made = pv.factory_made(ch) or self.tr("prof.factory.none")
        self.row(self.label(self.tr("prof.factory", what=made), tip=text),
                 self.button("factory", self.tr("prof.factory.pick"), lambda: self.pick_blueprint(n)))
        left = pv.ruined(ch, p["ruin"])
        if left:
            self.box.addWidget(self.label(self.tr("prof.ruined", n=left)))

    def _modes(self, p, ch, n):
        """One of several modes for a session (package 88): it stays until the player takes another one."""
        rows = pv.modes(ch, p)
        name, text = pv.entry_name(self.session, p["feat"])
        on = next((r for r in rows if r["on"]), None)
        self.box.addWidget(self.label("%s: %s" % (name, on["name"] if on else self.tr("prof.modes.none")), title=True, tip=text))
        if on is not None:
            self.box.addWidget(self.label(on["text"], muted=True))
            for word, value in on["numbers"]:
                self.box.addWidget(self.label("%s: %d" % (word, value)))
        self.box.addWidget(self.label(self.tr("prof.modes.pick"), muted=True))
        holder = QWidget()
        flow = FlowLayout(holder)
        for r in rows:
            flow.addWidget(self.button("mode:" + r["aid"], ("\u2713 " if r["on"] else "") + r["name"], lambda x=r: self.page.run(
                "use_active", fid=x["fid"], aid=x["aid"]), tip=r["text"]))
        self.box.addWidget(holder)

    def pick_blueprint(self, n):
        dlg = QInputDialog(self.page.block.win)
        dlg.setWindowTitle(self.tr("prof.factory.pick"))
        dlg.setLabelText(self.tr("prof.factory.which", n=n))
        names = {self.tr("prof.factory.unknown", name=name) if lvl is None else self.tr("prof.factory.level", name=name, n=lvl): (kind, e)
                 for kind, e, name, lvl in pv.blueprints(self.session, n)}
        own = self.tr("prof.factory.own")
        dlg.setComboBoxItems([own] + list(names))
        dlg.accepted.connect(lambda: self.own_bonus() if dlg.textValue() == own else self.page.run(
            "factory_choice", kind=names[dlg.textValue()][0], entry=names[dlg.textValue()][1]))
        return self._open(dlg)

    def own_bonus(self):
        """Its name, then its effects in the usual editor."""
        win = self.page.block.win
        name = win.ask_text(self.tr("prof.factory.own"), self.tr("prof.factory.name"), "")
        if not name:
            return None
        r = self.page.run("factory_choice", name=name)
        if r is not None and r.ok:
            self.page.open_effects("feats", pv.FACTORY)
        return r

    def _spell(self, p, ch, n):
        taken = pv.taken_spells(ch)
        self.row(self.label(self.tr(p["text"], n=n) + " " + self.tr("prof.chosen", taken=taken, most=n)),
                 self.button("spell", self.tr("prof.choose"), self.choose_spell, taken < n, "" if taken < n else self.tr("why.all_chosen")))

    def _tower(self, p, ch, n):
        used, most = pv.tower_slots(ch)
        title, text = pv.entry_name(self.session, p["feat"])
        self.box.addWidget(self.label(title, title=True, tip=text))
        self.row(self.label(self.tr("prof.tower.slots", used=used, most=most)),
                 self.button("add", self.tr("prof.tower.add"), self.add_bonus))
        inside = QCheckBox(self.tr("prof.tower.inside"))
        inside.setChecked(pv.inside(ch))
        inside.toggled.connect(lambda on: self.page.run("tower_switch", on=on, name=self.tr("prof.tower.status")))
        self.buttons["inside"] = inside
        self.box.addWidget(inside)
        mana = pv.mana_now(self.session)
        for b in pv.bonuses(self.session):
            iid = b["iid"]
            state = self.tr("prof.tower.mana", put=b["all"] - b["missing"], all=b["all"]) if b["missing"] \
                else self.tr("prof.tower.done" if pv.inside(ch) else "prof.tower.away")
            line = [self.label("%s - %s %s" % (b["name"], self.tr("prof.tower.cost", n=b["cost"]), state),
                               tip=b["text"])]
            if b["missing"]:
                line.append(self.button("pour:" + iid, self.tr("prof.tower.pour"), lambda i=iid: self.pour(i),
                                        mana > 0, "" if mana > 0 else self.tr("reason.no_mana_pour")))
            line.append(self.button("set:" + iid, self.tr("prof.tower.by_hand"), lambda i=iid: self.by_hand(i)))
            if b["library"]:
                line.append(self.button("know:" + iid, self.tr("prof.tower.knowledge"),
                                        lambda i=iid: self.knowledge(i)))
            line.append(self.button("remove:" + iid, self.tr("prof.tower.remove"),
                                    lambda i=iid: self.page.run("tower_remove", iid=i)))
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
                dlg.set_text("source", pv.FROM_PROFESSIONALISM)
            top = pv.top_circle(self.session)
            if top is not None and "circle" in dlg.widgets:
                dlg.set_text("circle", str(top))
        return dlg

    def add_bonus(self):
        dlg = QInputDialog(self.page.block.win)
        dlg.setWindowTitle(self.tr("prof.tower.add"))
        dlg.setLabelText(self.tr("prof.tower.which"))
        names = {pv.bonus_name(e): e for e in pv.bonus_entries(self.session)}
        own = self.tr("prof.tower.own")
        dlg.setComboBoxItems(list(names) + [own])
        dlg.accepted.connect(lambda: self.add_own() if dlg.textValue() == own else self.add(names[dlg.textValue()]))
        return self._open(dlg)

    def add(self, entry):
        """A bonus of the catalog: its record as a tower bonus (the command asks for the free slots)."""
        return self.page.run("tower_add", record=pv.catalog_record(entry), force=self.session.editor_mode)

    def add_own(self):
        dlg = QDialog(self.page.block.win)
        dlg.setWindowTitle(self.tr("prof.tower.own"))
        form = QFormLayout()
        from PySide6.QtWidgets import QLineEdit, QSpinBox
        name, cost, text = QLineEdit(), QSpinBox(), QLineEdit()
        cost.setRange(1, max(1, pv.tower_slots(self.session.character)[1]))
        form.addRow(self.tr("prof.tower.name"), name)
        form.addRow(self.tr("prof.tower.slot_count"), cost)
        form.addRow(self.tr("prof.tower.text"), text)
        lay = QVBoxLayout(dlg)
        lay.addLayout(form)
        box = ok_box.buttons(self.tr, "add")
        box.accepted.connect(dlg.accept)
        box.rejected.connect(dlg.reject)
        lay.addWidget(box)
        dlg.name_edit, dlg.cost_edit, dlg.text_edit = name, cost, text

        def save():
            if name.text().strip():
                self.page.run("tower_add", force=self.session.editor_mode,
                              record=pv.own_record(name.text().strip(), cost.value(), text.text().strip()))
        dlg.accepted.connect(save)
        return self._open(dlg)

    def pour(self, iid):
        most = min(pv.missing_mana(self.session, iid), max(0, pv.mana_now(self.session)))
        dlg = QInputDialog(self.page.block.win)
        dlg.setWindowTitle(self.tr("prof.tower.pour"))
        dlg.setInputMode(QInputDialog.IntInput)
        dlg.setOkButtonText(self.tr("do.apply"))
        dlg.setCancelButtonText(self.tr("dialog.cancel"))
        dlg.setLabelText(self.tr("prof.tower.how_much"))
        dlg.setIntRange(1, max(1, most))
        dlg.setIntValue(most)
        dlg.accepted.connect(lambda: self.page.run("tower_pour", iid=iid, mana=dlg.intValue()))
        return self._open(dlg)

    def by_hand(self, iid):
        got = next(b for b in pv.bonuses(self.session) if b["iid"] == iid)
        most = got["all"]
        dlg = QInputDialog(self.page.block.win)
        dlg.setWindowTitle(self.tr("prof.tower.by_hand"))
        dlg.setInputMode(QInputDialog.IntInput)
        dlg.setOkButtonText(self.tr("do.apply"))
        dlg.setCancelButtonText(self.tr("dialog.cancel"))
        dlg.setLabelText(self.tr("prof.tower.put", all=most))
        dlg.setIntRange(0, most)
        dlg.setIntValue(most - got["missing"])
        dlg.accepted.connect(lambda: self.page.run("tower_set", iid=iid, missing=most - dlg.intValue()))
        return self._open(dlg)

    def knowledge(self, iid):
        skills, have, count = pv.knowledge(self.session, iid)
        dlg = QDialog(self.page.block.win)
        dlg.setWindowTitle(self.tr("prof.tower.knowledge"))
        lay = QVBoxLayout(dlg)
        boxes = []
        for i in range(count):
            box = popups.Combo()
            for sid, name in skills:
                box.addItem(name, sid)
            box.setCurrentIndex(box.findData(have[i]) if i < len(have) else i)
            boxes.append(box)
            lay.addWidget(box)
        buttons = ok_box.buttons(self.tr, "save")
        buttons.accepted.connect(dlg.accept)
        buttons.rejected.connect(dlg.reject)
        lay.addWidget(buttons)
        dlg.boxes = boxes
        dlg.accepted.connect(lambda: self.page.run("tower_knowledge", iid=iid,
                                                   skills=[b.currentData() for b in boxes]))
        return self._open(dlg)
