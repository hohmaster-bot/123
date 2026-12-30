"""Steps 2 and 3 of the creation window (package 82 B4): the list of races / classes on the left, the card of the
chosen one on the right. One click takes it, another click on another one changes it; the choices it asks stand on the
card."""
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QHBoxLayout, QLineEdit, QRadioButton, QSpinBox, QVBoxLayout, QWidget

from wp.app import creation as cr
from wp.app import creation_facts as cf
from wp.app import creation_rows as rows
from wp.app import creation_view as cv
from wp.app import options_view as ov
from wp.app import ui_data
from wp.i18n import i18n
from wp.ui import auto_scale as asc
from wp.ui import components as cp
from wp.ui import creation_abilities
from wp.ui import creation_widgets as cw
from wp.ui import creation_gift as gb
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import popups
from wp.ui.dialogs import chosen_word
from wp.ui.flow_layout import FlowLayout
from wp.ui.options_dialog import OptionRows

LIST_WIDTH = 376                       # px of the list at scale 1 (UI): the name and its main numbers
CARD_WIDTH = 200                       # px: the card beside the list is not narrower at scale 1 (UI)
NUMBER_MAX = 99                        # input limit of a typed class number (UI)
DIE_SIZES = (4, 6, 8, 10, 12)          # the dice offered for an own class (UI; typed into hit_die)


class PickPage(cw.Page):
    """The frame of both steps: the list and the card."""

    shape = None                       # was the list above the card at the last build

    def __init__(self, window):
        super().__init__(window)
        self.unfolded = set()          # the abilities whose text is seen

    def scale(self):
        return asc.number(self.win.main.session)

    def narrow(self):
        """No room for the list beside the card (a small window, a large scale): it stands above the card."""
        return 0 < self.width() < (LIST_WIDTH + CARD_WIDTH) * self.scale()

    def resized(self):
        if self.shape is not None and self.narrow() != self.shape:
            QTimer.singleShot(0, self, self.refresh)

    def build(self, lay):
        self.shape = self.narrow()
        row = QVBoxLayout() if self.shape else QHBoxLayout()
        side = QWidget()
        if self.shape:
            left = FlowLayout(side)
            self.fill_list(left)
        else:
            left = QVBoxLayout(side)
            left.setContentsMargins(0, 0, 0, 0)
            self.fill_list(left)
            left.addStretch(1)
            side.setFixedWidth(int(LIST_WIDTH * self.scale()))
        row.addWidget(side)
        card = QWidget()
        right = QVBoxLayout(card)
        right.setContentsMargins(0, 0, 0, 0)
        self.fill_card(right)
        right.addStretch(1)
        row.addWidget(card, 1)
        lay.addLayout(row)

    def choice(self, text, chosen, on, focus, facts=""):
        """The name at the left, its main numbers at the right edge."""
        b = nk.Button(text, "b", look=lk.OPEN)
        b.sign, b.tail = "", facts
        nk.paint(b, "left", True)
        nk.paint(b, "shown", chosen or None)
        b.setAutoDefault(False)
        b.setCheckable(True)
        b.setChecked(chosen)
        b.setProperty(cw.FOCUS, focus)
        b.setAccessibleName("%s, %s" % (text, facts) if facts else text)
        b.setToolTip(facts)
        if self.shape:
            b.setFixedWidth(int(LIST_WIDTH * self.scale()))
        b.clicked.connect(lambda _=False: QTimer.singleShot(0, b, on))
        return b

    def run(self, command, **params):
        r = self.session.dispatch(command, **params)
        if not r.ok:
            self.win.message(i18n.text_for(r, self.win.lang()))
        return r

    def ability_choices(self, lay, head):
        tr = self.tr
        of = "%s:%s" % (head, self.win.draft[head].get("id", ""))
        for fid, title, kind, value, values in cv.ability_choices(self.session, head):
            combo = popups.Combo()
            combo.addItem(tr("creation.choose"), "")
            for v, key in values:
                combo.addItem(tr(key) if kind in ("stat", "list") else key if kind in ("weapon", "held") else rows.skill_name(tr, v), v)
            combo.setCurrentIndex(max(0, combo.findData(value)))
            combo.setProperty(cw.FOCUS, "choice_" + fid)
            send = lambda c=combo, f=fid: QTimer.singleShot(0, c, lambda: self.run("set_ability_choice", fid=f, value=chosen_word(c), of=of))
            combo.activated.connect(lambda _=0, go=send: go())
            if fid in self.session.view("choices")["own"]:                 # package 88: or a word of the player
                combo.setEditable(True)
                combo.setToolTip(tr("choices.own_tip"))
                combo.lineEdit().editingFinished.connect(lambda go=send, c=combo, v=value: chosen_word(c) != v and go())
            lay.addWidget(cw.label(title, "block_title"))
            if not value:
                lay.addWidget(cw.label("%s %s" % (cp.KINDS["signs"]["warning"], tr("creation.open_choice")), "warning"))
            lay.addWidget(combo)

    def ability(self, lay, entry, extra=""):
        """The name; a press unfolds its text (package 95.7), the page remembers what is unfolded."""
        name, text = str(entry.get("name") or entry["id"]), str(entry.get("text") or entry.get("description") or "")
        b = nk.Button(name, "b", look=lk.OPEN)
        b.tail = extra
        nk.paint(b, "left", True)
        b.setAutoDefault(False)
        b.setProperty(cw.FOCUS, "fold_" + entry["id"])
        lay.addWidget(b)
        if not text:
            b.sign = ""
            return
        said = cw.label(text)
        lay.addWidget(said)

        def turn(on):
            (self.unfolded.add if on else self.unfolded.discard)(entry["id"])
            b.sign = lk.DOWN if on else lk.RIGHT
            said.setVisible(on)
            b.update()
        turn(entry["id"] in self.unfolded)
        b.clicked.connect(lambda _=False: turn(entry["id"] not in self.unfolded))

    def sign(self, ref):
        """[the mark of a gift] or []."""
        found = gb.mark_of(self.tr, self.win, self.session, ref)
        return [found] if found is not None else []

    def priced(self, lay, kind, entry, of):
        """A paid ability: the price and "Buy" right here (the same purse and receipt as step 4)."""
        tr, price = self.tr, entry.get("price")
        self.ability(lay, entry, tr("creation.price", n=price))
        step = next((s for s in self.session.draft["steps"] if s["params"].get("take") == [kind, entry["id"]]
                     and s["of"] == of and self.session.result(s["key"]).ok), None)
        if step is not None:
            lay.addWidget(cw.flow(cw.label("%s %s" % (cp.KINDS["signs"]["success"], tr("creation.bought")), "success",
                                           False), *self.sign("feats:" + entry["id"]),
                                  cw.button(tr("creation.take_back"), lambda: self.session.remove(step["key"]),
                                            focus="back_" + entry["id"])))
            return
        got = ui_data.take_params(self.session, kind, entry["id"])
        refusal = ui_data.catalog_offer(self.session, kind, entry["id"])["buy"]
        buy = cw.button(tr("creation.buy"), lambda: self.run("catalog_buy", of=of, **got), focus="buy_" + entry["id"],
                        enabled=refusal is None, kind=cp.PRIMARY)
        lay.addWidget(cw.flow(buy, gb.of_purchase(tr, self.win, self.session, "catalog_buy", got, self.send,
                                                  "give_" + entry["id"])))
        if refusal is not None:
            lay.addWidget(cw.label(i18n.text_for(refusal, self.win.lang()), "muted"))


class RacePage(PickPage):
    def fill_list(self, lay):
        tr, current = self.tr, self.win.draft["race"]
        others = False
        for rid, name, mine in cv.races(self.session):
            if not mine and not others:
                others = True
                lay.addWidget(cw.label(tr("creation.other_sets"), "muted"))
            lay.addWidget(self.choice(name, current.get("id") == rid, lambda x=rid: self.session.set_race(x),
                                      "race_" + rid, cf.race_facts(tr, self.session, rid)))
        lay.addWidget(self.choice(tr("creation.own_race"), bool(current.get("own")) and not current.get("id"),
                                  lambda: self.session.set_race(own=self.tr("creation.own_race")), "race_own", tr("creation.fact.own")))

    def fill_card(self, lay):
        tr, current = self.tr, self.win.draft["race"]
        box, inner = cw.frame()
        lay.addWidget(box)
        if current.get("own"):
            inner.addWidget(cw.label(tr("creation.own_race"), "block_title"))
            field = QLineEdit(current["own"])
            field.setProperty(cw.FOCUS, "own_race")
            field.editingFinished.connect(lambda: field.text() != current["own"] and QTimer.singleShot(
                0, lambda: self.session.set_race(own=field.text() or tr("creation.own_race"))))
            inner.addWidget(field)
            inner.addWidget(cw.label(tr("creation.own_race_hint"), "muted"))
            return
        rid = current.get("id", "")
        if not rid:
            inner.addWidget(cw.label(tr("creation.pick_race"), "muted"))
            return
        free, paid = cv.race_abilities(self.session, rid)
        inner.addWidget(cw.label(rows.entry_name(self.session, "packs", rid), "title"))
        inner.addWidget(cw.label(self.summary(), "muted"))
        self.ability_choices(inner, "race")
        of = "race:" + rid
        for choice in cv.race_data(self.session, "one_of"):
            self.one_of(inner, choice, of)
        for choice in cv.race_data(self.session, "copy"):
            self.copy(inner, choice, of)
        for entry in free:
            if entry.get("text") or entry.get("description"):      # the others are the numbers above
                self.ability(inner, entry)
        if paid:
            box2, more = cw.frame(tr("creation.paid_traits"))
            lay.addWidget(box2)
            for entry in paid:
                self.priced(more, "race_abilities", entry, of)

    def summary(self):
        tr, sheet = self.tr, self.session.view("sheet")
        table = sheet["ability_table"]
        parts = ["%s %+d" % (tr("stat." + a), table[a]["race"]) for a in cv.ABILITIES if table[a]["race"]]
        stats = ", ".join(parts) or tr("creation.no_stat_change")
        speed = tr("creation.speed", n=sheet["speed"])
        hp = cv.race_hp(self.session)
        if hp:
            speed = tr("creation.pair", name=tr("creation.num.hp"), value="%+d" % hp) + ", " + speed
        languages = ", ".join(x.name for x in self.session.character.languages)
        return "\n".join(x for x in (stats, speed, tr("creation.languages", list=languages) if languages else "") if x)

    def one_of(self, lay, choice, of):
        tr, taken = self.tr, cv.one_of_taken(self.session, choice)
        lay.addWidget(cw.label(tr("creation.history_roll", die=choice["die"]), "block_title"))
        if not taken:
            lay.addWidget(cw.label("%s %s" % (cp.KINDS["signs"]["warning"], tr("creation.open_choice")), "warning"))
        for option in choice["options"]:
            kind, eid = option["entry"].split(":", 1)
            entry = ui_data.catalog_entry(self.session, kind, eid) or {"id": eid}
            radio = QRadioButton("%d-%d  %s" % (option["from"], option["to"], entry.get("name", eid)))
            radio.setChecked(taken == option["entry"])
            radio.setProperty(cw.FOCUS, "history_" + eid)
            radio.clicked.connect(lambda _=False, c=choice, o=option["entry"]: QTimer.singleShot(
                0, lambda: self.take_one(c, o, of)))
            lay.addWidget(radio)
            if taken == option["entry"]:
                lay.addWidget(cw.label(str(entry.get("text", ""))))

    def take_one(self, choice, wanted, of):
        options = [o["entry"].split(":", 1) for o in choice["options"]]
        for step in list(self.session.draft["steps"]):
            if step["params"].get("take") in options:
                cr.remove_step(self.session.draft, step["key"])
        self.session.rebuild(tell=False)
        kind, eid = wanted.split(":", 1)
        self.run("catalog_add", of=of, **ui_data.take_params(self.session, kind, eid))

    def copy(self, lay, choice, of):
        tr = self.tr
        holder = ui_data.catalog_entry(self.session, "race_abilities", choice["holder"]) or {}
        lay.addWidget(cw.label(tr("creation.copy_title", name=holder.get("name", choice["holder"])), "block_title"))
        for kind, found in cv.copies(self.session, choice).items():
            for key, name in found:
                lay.addWidget(cw.flow(cw.label("%s %s" % (cp.KINDS["signs"]["success"], name), "success", False),
                                      cw.button(tr("creation.take_back"), lambda k=key: self.session.remove(k),
                                                focus="copy_back_%d" % key)))
            if found:
                continue
            combo = popups.Combo()
            for entry in sorted(cv.listed(self.session, kind), key=lambda e: str(e.get("name", ""))):
                if kind == "race_abilities" and (entry.get("race") == of.split(":")[1] or entry.get("choice")):
                    continue
                combo.addItem(str(entry.get("name") or entry["id"]), entry["id"])
            combo.setProperty(cw.FOCUS, "copy_" + kind)
            lay.addWidget(cw.label(tr("creation.copy_" + kind), "muted"))
            if not combo.count():      # package 90: a rule set without such entries: nothing to press
                lay.addWidget(cw.label(tr("creation.nothing"), "muted"))
                continue
            lay.addWidget(cw.flow(combo, cw.button(tr("creation.take"), lambda c=combo, k=kind: self.take_copy(
                k, c.currentData(), choice["holder"], of), focus="copy_take_" + kind)))

    def take_copy(self, kind, eid, holder, of):
        if self.run("catalog_add", of=of, **ui_data.take_params(self.session, kind, eid)).ok:
            self.run("set_held_by", collection="feats", oid=eid, holder="feat:" + holder, of=of)


class ClassPage(PickPage):
    def fill_list(self, lay):
        tr, current = self.tr, self.win.draft["class"].get("id", "")
        samples = False
        for cid, name, sample in cv.classes(self.session):
            if sample and not samples:
                samples = True
                lay.addWidget(cw.label(tr("creation.samples"), "muted"))
            lay.addWidget(self.choice(name, current == cid, lambda x=cid: self.session.set_class(x), "class_" + cid,
                                      cf.class_facts(tr, self.session, cid)))
        lay.addWidget(self.choice(tr("creation.own_class"), current == "own_class", lambda: self.session.set_class(
            "own_class", {"name": self.tr("creation.own_class"), "hit_die": DIE_SIZES[2]}), "class_own", tr("creation.fact.own")))

    def fill_card(self, lay):
        tr, choice = self.tr, self.win.draft["class"]
        cid = choice.get("id", "")
        box, inner = cw.frame()
        lay.addWidget(box)
        if not cid:
            inner.addWidget(cw.label(tr("creation.pick_class"), "muted"))
            return
        entry = ui_data.catalog_entry(self.session, "classes", cid) or {}
        ch = self.session.character
        inner.addWidget(cw.label(ch.class_info.name if ch.class_info else cid, "title"))
        if cid == "own_class":
            self.own(inner, choice)
            creation_abilities.block(self, lay, cid)
            return
        inner.addWidget(cw.label(self.summary(entry), "muted"))
        if entry.get("typed_numbers"):
            inner.addWidget(cw.label(tr("creation.typed_numbers"), "muted"))
            self.numbers(inner, choice, ("bab", "fort", "ref", "will"))
        if entry.get("professionalism_text"):
            inner.addWidget(cw.label(entry["professionalism_text"]))
        self.ability_choices(inner, "class")
        for group, allowed, options in cv.class_groups(self.session, cid):
            self.group(lay, cid, group, allowed, options)
        box2, more = cw.frame(tr("creation.class_abilities"))
        lay.addWidget(box2)
        for ability in cv.class_abilities(self.session, cid):
            level = int(ability.get("level", 1))
            now = tr("creation.at_once") if level <= ch.level else tr("creation.from_level", level=level)
            if ability.get("price"):
                self.priced(more, "class_abilities", ability, "class:" + cid)
            else:
                self.ability(more, ability, now)
        creation_abilities.block(self, lay, cid)

    def summary(self, entry):
        tr, ch = self.tr, self.session.character
        res = self.session.view("resources")
        parts = [tr("creation.hit_die", n=ch.class_info.hit_die or ch.hit_die)]
        if res["mana"]["max"]:
            parts.append(tr("creation.pair", name=tr("creation.num.mana"), value=res["mana"]["max"]))
        table = entry.get("circle_table") or ()
        if table:
            parts.append(tr("creation.max_circle", n=table[min(ch.level, len(table)) - 1]))
        return "   ".join(parts)

    def numbers(self, lay, choice, keys, die=False):
        tr, own = self.tr, choice.get("own", {})
        parts = []
        for key in keys:
            spin = QSpinBox()
            spin.setRange(-NUMBER_MAX, NUMBER_MAX)
            spin.setKeyboardTracking(False)
            spin.setValue(int(own.get(key) or 0))
            spin.setProperty(cw.FOCUS, "num_" + key)
            spin.valueChanged.connect(lambda v, k=key: QTimer.singleShot(0, self, lambda: self.set_own(k, v)))
            parts.append(cw.pair(tr("creation.num." + key), spin))
        lay.addWidget(cw.flow(*parts))

    def set_own(self, key, value):
        choice = self.win.draft["class"]
        if choice.get("own", {}).get(key) != value:
            self.session.set_class(choice["id"], dict(choice.get("own", {}), **{key: value}))

    def own(self, lay, choice):
        tr, own = self.tr, choice.get("own", {})
        field = QLineEdit(own.get("name", ""))
        field.setProperty(cw.FOCUS, "own_class_name")
        field.editingFinished.connect(lambda: QTimer.singleShot(
            0, lambda: self.set_own("name", field.text() or tr("creation.own_class"))))
        die = popups.Combo()
        for n in DIE_SIZES:
            die.addItem("d%d" % n, n)
        die.setCurrentIndex(max(0, die.findData(own.get("hit_die"))))
        die.setProperty(cw.FOCUS, "own_class_die")
        die.activated.connect(lambda _=0: QTimer.singleShot(0, self, lambda: self.set_own("hit_die", die.currentData())))
        lay.addWidget(cw.flow(cw.pair(tr("creation.name"), field), cw.pair(tr("creation.die"), die)))
        lay.addWidget(cw.label(tr("creation.own_class_hint"), "muted"))
        self.numbers(lay, choice, ("bab", "fort", "ref", "will"))

    def points(self, lay, cid, group):
        """Options taken by points (package 89B): plus = a choice of the draft, minus takes the last one back."""
        g = ov.group(self.session, group)
        plan = ov.counts(self.session.character, group)
        lay.addWidget(cw.label(self.tr("creation.group." + group), "title"))
        self.option_rows = OptionRows(self.tr, g, plan, self.option_less, lambda x: self.option_more(cid, x))
        lay.addWidget(self.option_rows)

    def option_more(self, cid, oid):
        command, params = cv.option_command(self.session, oid)
        return self.run(command, of="class:" + cid, **params)

    def option_less(self, oid):
        key = cv.option_step(self.session, oid, last=True)
        return None if key is None else self.session.remove(key)

    def group(self, lay, cid, group, allowed, options):
        tr = self.tr
        if group in ov.GROUPS:
            return self.points(lay, cid, group)
        taken = sum(1 for o in options if o[4])
        box, inner = cw.frame(tr("creation.group." + group) if tr("creation.group." + group) != "creation.group." + group
                              else group)
        lay.addWidget(box)
        if allowed is not None:
            line = tr("creation.pick_n", n=allowed, taken=taken)
            if taken < allowed:
                inner.addWidget(cw.label("%s %s" % (cp.KINDS["signs"]["warning"], line), "warning"))
            else:
                inner.addWidget(cw.label(line, "muted"))
        buttons = []
        for oid, name, level, abilities, chosen in options:
            tip = "\n\n".join(str(a.get("text", "")) for a in abilities if a.get("text"))
            text = name if not level else "%s (%s)" % (name, tr("creation.from_level", level=level))
            b = self.choice(text, chosen, lambda x=oid, on=chosen, one=allowed == 1: self.toggle(cid, group, x, on, one),
                            "option_" + oid)
            b.setToolTip(tip)
            if chosen:
                buttons.append(b)
                continue
            command, params = cv.option_command(self.session, oid)
            buttons.append(gb.beside(b, gb.of_purchase(tr, self.win, self.session, command, params, self.send,
                                                       "give_option_" + oid)))
        inner.addWidget(cw.flow(*buttons))
        for _oid, _name, _level, abilities, chosen in options:
            if chosen:
                step = cr.step_of(self.session.draft, cv.option_step(self.session, _oid))
                if step is not None and step.get("gm"):
                    made = self.session.result(step["key"]).made.get("feats", ())
                    signs = [x for fid in made for x in self.sign("feats:" + fid)][:1]
                    if signs:
                        inner.addWidget(cw.flow(*signs))
                for ability in abilities:
                    self.ability(inner, ability)

    def toggle(self, cid, group, oid, chosen, single):
        key = cv.option_step(self.session, oid)
        if chosen:
            if key is not None:
                self.session.remove(key)
            return
        if single:       # "choose one": the other one goes
            for _g, _a, options in [g for g in cv.class_groups(self.session, cid) if g[0] == group]:
                for other in options:
                    step = cv.option_step(self.session, other[0]) if other[4] else None
                    if step is not None:
                        cr.remove_step(self.session.draft, step)
            self.session.rebuild(tell=False)
        command, params = cv.option_command(self.session, oid)
        self.run(command, of="class:" + cid, **params)
