"""The creatures of the new main screen (package 95.4 and point 4; the drawing ergo_creatures.html): the tab "Creatures" = a card for each,
equal ones one card "Eagle x3" with a number for each; the numbers and the statuses are those of the chosen one, a number whose creature has
a status carries a mark. The card of a status of a creature is the card of the hero's: stacks 1-9, the rounds with arrows, take off."""
from PySide6.QtWidgets import QHBoxLayout, QSizePolicy, QVBoxLayout

from wp.app import creature_view as cv
from wp.app import status_list as sl
from wp.i18n import numbers as num
from wp.ui import components as cp
from wp.ui import creature_card as cc
from wp.ui import creature_play as play
from wp.ui import creature_ref
from wp.ui import hover_card as hc
from wp.ui import ns_card as nc
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import tube
from wp.ui.ns_creature import frame
from wp.ui.ns_strip import tl_words
from wp.ui.tab_summons import SummonsPage

MARK = "\u2022"                        # a creature of a group with a status on it
ANY_WIDTH = 16777215                   # Qt: no limit
ACROSS = 3                             # the numbers of a group: so many in a row


def status_text(st):
    return st["name"] + (" \u00d7%d" % st["stacks"] if st["stacks"] > 1 else "") + st["mark"] + ("" if st["rounds"] is None else nk.DOT + str(st["rounds"]))


def status_card(win, run, cid, sid, at):
    """The same as the card of a status of the hero."""
    tr = win.tr

    def fill(card):
        b = cv.card(win.session, cid)
        st = next((x for x in b["statuses"] if x["id"] == sid), None) if b is not None else None
        if st is None:
            card.close()
            return
        card.head(status_text(st), b["head"]["name"])
        if st["note"]:
            card.note(st["note"], "line")
        card.note(tr("card.stacks"))
        cr = next((c for c in win.session.character.creatures if c.cid == cid), None)
        numbers = sl.stack_numbers(next((s for s in cr.statuses if s.sid == sid), None) if cr is not None else None)
        g = nk.Grid(len(numbers))
        g.lay.setHorizontalSpacing(2)
        for n in numbers:
            d = card.buttons["stack:%d" % n] = nk.Button(str(n), "small")
            d.setCheckable(True)
            d.setChecked(n == max(1, st["stacks"]))
            d.clicked.connect(lambda _=False, v=n: card.answer(run("creature_status_stacks", cid=cid, sid=sid, stacks=v)))
            g.put(d)
        card.outer.addWidget(g)
        if st["rounds"] is not None and st["active"]:
            s = nk.Stepper(lambda n, now=st["rounds"]: card.answer(run("creature_status_rounds", cid=cid, sid=sid, rounds=max(0, now + n))), "line")
            s.put(st["rounds"])
            s.set_scale(card.scale, least=30)
            card.named(tr("card.rounds"), s)
        card.rule()
        on = st["active"]
        card.line(("off", tr("statuses.end" if on else "statuses.on"), lambda: run("creature_end_status" if on else "creature_start_status", cid=cid, sid=sid),
                   {"kind": "primary"}), ("drop", tr("creature.status_drop"), lambda: run("creature_drop_status", cid=cid, sid=sid)))
    return nc.show(win, fill, at)


def crossed(b, run, cid, sid, tr):
    """The cross of a status of a creature: one press takes it off, undo brings it back (package 101, B2)."""
    b.sign = lk.CROSS
    b.setToolTip("\n".join(x for x in (b.toolTip(), tr("status.cross_tip")) if x))
    b.crossed.connect(lambda: run("creature_drop_status", cid=cid, sid=sid))
    return b


def groups(found):
    """((the name, (block, ...)), ...): the ones called from the same template with the same name stand in one card, companions alone."""
    out = {}
    for b in found:
        h = b["head"]
        same = (h["template"], h["name"]) if h["template"] and h["tier"] != cv.COMPANION else h["id"]
        out.setdefault(same, []).append(b)
    return tuple(tuple(v) for v in out.values())


class NewSummons(SummonsPage):
    def __init__(self, block):
        super().__init__(block)
        self.chosen, self.open_off, self.cards = {}, False, {}

    def show_data(self, tr, s):
        """The living ones as cards, then "Switched off - 1"."""
        self.call.setText(tr("creature.call"))
        self.new.setText(tr("creature.new"))
        cp.drop_focus(self.list)
        while self.rows_.count():
            w = self.rows_.takeAt(0).widget()
            w.hide()
            w.setParent(None)
            w.deleteLater()
        self.rows_.setSpacing(nk.px(lk.INK["scale"], "between_y"))
        self.row_buttons, self.cards = {}, {}
        found = cv.listed(s)
        there = [b for b in found if not b["head"]["down"] and (b["head"]["active"] or b["head"]["tier"] == cv.COMPANION)]            # package 101, A8: a companion that was let go stays, grey
        there.sort(key=lambda b: not b["head"]["active"])
        away = [b for b in found if b not in there]
        for g in groups(there):
            self.rows_.addWidget(self._card(tr, s, g))
        if away:
            head = nk.Button(tr("ns.beasts.off", n=len(away)), "b", look=lk.OPEN)
            head.sign = lk.DOWN if self.open_off else lk.RIGHT
            nk.paint(head, "left", True)
            head.clicked.connect(lambda _=False: self._turn())
            self.rows_.addWidget(head)
            self.off_button = head
            for b in away if self.open_off else ():
                self.rows_.addWidget(self._row(tr, s, b))
        self.refs = creature_ref.refs(self, s)
        for w in self.refs:
            self.rows_.addWidget(w)
        self.summary.setText("" if found or self.refs else tr("creature.none"))
        self.summary.setVisible(not (found or self.refs))

    def new_one(self):
        """First a sample ("like a wolf"), then its card; "empty card" = the form with every field (package 95.4)."""
        tr, s = self._tr, self.session
        found = [(e["name"], e) for e in cv.animals(s)]
        return nc.actions(self.win, self.new, tr("creature.new_like"), [("empty", tr("creature.new_empty"), super().new_one)] + [
            ("like:%s" % e["id"], name, lambda e=e: self.like(e)) for name, e in found])

    def like(self, entry):
        """An own creature with the numbers of the sample; its page opens, everything on it can be changed."""
        name = self.win.ask_text(self._tr("creature.new"), self._tr("creature.new_name"), entry["name"])
        if not (name or "").strip():
            return None
        fields = {k: v for k, v in entry.items() if k not in ("id", "sample", "called_by", "name_en")}
        r = self.block.run("create_creature", fields=dict(fields, name=name.strip(), origin_kind="own", origin=""))
        if r is not None and r.ok:
            self.win.creatures.show_creature(r.info["id"])
        return r

    def _turn(self):
        self.open_off = not self.open_off
        self._show()

    def pick(self, key, cid):
        self.chosen[key] = cid
        self._show()

    def _button(self, kept, key, text, do, tip="", look=lk.ACT):
        b = kept[key] = nk.Button(text, "b", look=look)
        if look == lk.OPEN:
            b.sign = ""
        b.setToolTip(tip)
        b.clicked.connect(lambda _=False: do())
        return b

    def _card(self, tr, s, group):
        """The portrait, the name, "companion - actions 2 of 3", AC; the HP with arrows; its attacks: name, hit, damage, note."""
        scale, ids = lk.INK["scale"], [b["head"]["id"] for b in group]
        key = ids[0]
        now = self.chosen.get(key) if self.chosen.get(key) in ids else key
        b = next(x for x in group if x["head"]["id"] == now)
        h, run, win = b["head"], self.block.run, self.win
        box = frame("creature", scale)
        lay, kept = box.layout(), {}
        self.cards[key] = self.row_buttons[now] = kept
        top = QHBoxLayout()
        top.setSpacing(nk.px(scale, "between_x"))
        top.addWidget(cc.picture_label(s, b, max(1, round(PORTRAIT * scale))))
        words = QVBoxLayout()
        words.setSpacing(0)
        words.addWidget(nk.Elided(h["name"] + (" \u00d7%d" % len(group) if len(group) > 1 else ""), "value"))
        kind = tr("creature.kind_companion" if h["tier"] == cv.COMPANION else "creature.kind_called")
        acts = tr("ns.beasts.actions", n=h["actions"], most=h["actions_max"]) if h["actions_max"] and h["acts"] else ""
        words.addWidget(nk.Elided(nk.DOT.join(x for x in (kind, acts, cv.life_words(tr, h)) if x), "word"))
        top.addLayout(words, 1)
        side = cv.ac_words(tr, b)
        top.addWidget(nk.label(side[0] if side else "", "line"))
        on = self._button(kept, "switch", tr(("creature.let_go_do" if h["tier"] == cv.COMPANION else "creature.switch_off") if h["active"] else "creature.to_field"), lambda: run("creature_toggle_active", cid=now), tr("creature.switch_tip"))
        on.setFixedWidth(max(1, round(SWITCH_W * scale)))
        top.addWidget(on)
        go = self._button(kept, "open", tr("creature.open"), lambda: win.creatures.show_creature(now) if hasattr(win.creatures, "show_creature") else win.creatures.apart(now), look=lk.OPEN)
        go.setFixedWidth(max(1, round(OPEN_W * scale)))
        top.addWidget(go)
        lay.addLayout(top)
        if not h["active"]:                    # let go: grey, one line, "to the field" brings it back
            for w in box.findChildren(nk.Elided) + box.findChildren(nk.QLabel):
                nk.paint(w, "ns", "word")
            go.setEnabled(False)
            go.setToolTip(tr("creature.let_go_tip"))
            box.setProperty("let_go", True)
            return box
        lay.addLayout(self._hp(kept, h, run, scale))
        if len(group) > 1:
            lay.addWidget(self._numbers(kept, key, now, group, scale))
        if b["statuses"]:
            grid = nk.Grid(ACROSS)
            grid.set_scale(scale)
            for st in b["statuses"]:
                x = self._button(kept, "status:" + st["id"], status_text(st) if st["active"] else tr("creature.status_off", name=status_text(st)), lambda: None, st["note"], lk.OPEN)
                x.clicked.connect(lambda _=False, i=st["id"], at=x: status_card(win, run, now, i, at))
                crossed(x, run, now, st["id"], tr)
                grid.put(x)
            lay.addWidget(grid)
        for i, name, hit, dmg, tip in cv.attack_buttons(tr, b):
            lay.addLayout(self._attack(tr, s, b, kept, now, scale, (i, name, hit, dmg, tip)))
        return box

    def _hp(self, kept, h, run, scale):
        row = QHBoxLayout()
        row.setSpacing(nk.px(scale, "between_x"))
        bar = cc.bar(self.win, h, cc.BAR_W)
        high = nk.px(scale, "res_bar")
        bar.set_look(tube.FLAT, "big", dict(self.win.tokens, target=high), ANY_WIDTH, high)
        bar.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        bar.setMinimumWidth(1)
        bar.setMaximumWidth(ANY_WIDTH)
        bar.setToolTip(self._tr("creature.bar_tip"))
        bar.clicked.connect(lambda _r="", c=h["id"]: play.set_hp(self.win, run, c))
        minus, plus = nk.arrow(nk.LEFT, lambda: run("creature_damage", cid=h["id"], amount=1)), nk.arrow(nk.RIGHT, lambda: run("creature_heal", cid=h["id"], amount=1))
        kept.update(hp_minus=minus, hp_plus=plus)
        row.addWidget(bar, 1)
        for a in (minus, plus):
            a.setFixedSize(nk.px(scale, "arrow_w"), nk.px(scale, "arrow_h"))
        row.addWidget(minus)
        row.addWidget(nk.label(tl_words((h["hp"], h["hp_max"])) + (" +%d" % h["temp_hp"] if h["temp_hp"] else ""), "value"))
        row.addWidget(plus)
        return row

    def _numbers(self, kept, key, now, group, scale):
        """"No 1: 5 / 5" of each; one is chosen; a mark = there is a status on it."""
        grid = nk.Grid(ACROSS)
        grid.set_scale(scale)
        for i, x in enumerate(group):
            h = x["head"]
            text = self._tr("ns.beasts.number", n=i + 1, hp=num.of(h["hp"], h["hp_max"])) + (" " + MARK if any(st["active"] for st in x["statuses"]) else "")
            n = self._button(kept, "number:%d" % (i + 1), text, lambda c=h["id"]: self.pick(key, c), ", ".join(status_text(st) for st in x["statuses"]), lk.TAB)
            n.setCheckable(True)
            n.setChecked(h["id"] == now)
            grid.put(n)
        return grid

    def _attack(self, tr, s, b, kept, cid, scale, line):
        i, name, hit, dmg, tip = line
        row, run = QHBoxLayout(), self.block.run
        row.setSpacing(nk.px(scale, "between_x"))
        card_hit, card_damage = cv.attack_cards(tr, s, b, i)
        spends = b["attack"]["attacks"][i]["spends"]
        if hit or spends:
            a = self._button(kept, "hit:%d" % i, name, lambda: (play.attack if hit else play.worked)(self.win, run, cid, i), tip)
            a.tail, a.tail_strong = hit.rsplit(" ", 1)[-1], True
            if card_hit is not None:
                hc.attach(a, card_hit, sides=hc.UNDER)
        else:
            a = nk.Elided(name, "line")
        row.addWidget(a, 1)
        if dmg:
            d = self._button(kept, "damage:%d" % i, dmg, lambda: play.damage(self.win, run, cid, i), tr("creature.throw_tip"))
            hc.attach(d, card_damage, sides=hc.UNDER)
            row.addWidget(d, 1)
        row.addWidget(nk.Elided(b["attack"]["attacks"][i]["note"], "word"), 1)
        return row


PORTRAIT, OPEN_W, SWITCH_W = 30, 76, 104              # px at 100 %
