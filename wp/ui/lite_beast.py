"""The card of a creature in Lite (package 96.1; drawing ergo_lite_more.html 2; 360 px): its HP, actions and reaction, pain, the morale of
the hero, its attacks and special attacks, what is on it (point 4 of the task), its saves and CMB. Every number that can be thrown is
thrown from here; the card stays open and shows the new numbers, a press beside it closes it."""
from PySide6.QtWidgets import QHBoxLayout, QWidget

from wp.app import creature_view as cv
from wp.app import roll_read as rr
from wp.i18n import numbers as num
from wp.ui import components as cp
from wp.ui import creature_dots as dots
from wp.ui import creature_play as play
from wp.ui import hover_card as hc
from wp.ui import ns_beasts as nb
from wp.ui import ns_card as nc
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import ns_parts as np
from wp.ui.lite_parts import Bar, px

HIT_W, NAME_W, HURT_W = 44, 118, 92


class BeastCard:
    """What the shared parts of a creature ask of its card: run, the buttons, the window."""

    def __init__(self, lite, cid, at):
        self.lite, self.win, self.cid, self.at = lite, lite.win, cid, at
        self.host, self.card = lite.win.creatures.host, None

    @property
    def buttons(self):
        return self.card.buttons

    def data(self):
        return cv.card(self.win.session, self.cid)

    def run(self, command, **params):
        r = self.host.run(command, **params)
        self.again()
        return r

    def throw(self, do):
        got = do()
        self.again()
        return got

    def again(self):
        """The numbers of now; the part under the card was made anew by the command."""
        cell = self.lite.parts["beasts"].cell(self.cid)
        if self.card is not None and not self.card.closed:
            self.card.anchor = cell if cell is not None else None
            self.card.reload()

    def _button(self, key, text, do, tip="", kind=""):
        b = nk.Button(text, "b", kind if kind == cp.PRIMARY else "")
        b.setToolTip(tip)
        b.clicked.connect(lambda _=False: do())
        self.card.buttons[key] = b
        return b

    # ------------------------------------------------------------ the card
    def fill(self, card):
        self.card = card
        b = self.data()
        if b is None:
            card.close()
            return
        tr, h, s = self.win.tr, b["head"], card.scale
        ac = b["defence"]["ac_cells"].get("2")
        card.head(h["name"], "%s %s" % (tr("ac.short"), num.plain(ac)) if ac is not None else "")
        card.total.setToolTip(cv.line(tr, b))
        self._hp(card, h)
        self._mind(card, b)
        self._attacks(card, b)
        last = rr.of_creature(tr, self.win.session, self.cid)      # point 7: what its last throw gave
        if last:
            card.outer.addWidget(nk.Elided(last, "line"))
        self._statuses(card, b)
        saves = [self._button("save:" + k, name, lambda k=k: self.throw(lambda: play.save(self.win, self.host.run, self.cid, k)), tr("creature.throw_tip"))
                 for k, name, _n in cv.save_buttons(tr, b)]
        for w, (_k, _name, n) in zip(saves, cv.save_buttons(tr, b)):
            w.tail, w.tail_strong = n, True
        if b["attack"]["cmb"] is not None:
            w = self._button("cmb", tr("number.short.cmb"), lambda: self.throw(lambda: play.cmb(self.win, self.host.run, self.cid)), tr("creature.throw_tip"))
            w.tail, w.tail_strong = num.signed(b["attack"]["cmb"]), True
            saves.append(w)
        for i in range(0, len(saves), 2):
            card.line(*saves[i:i + 2])
        card.button("open", tr("lite.corner.beast_all"), lambda: self.lite.show_kind("summons")).dress(lk.OPEN, lk.RIGHT)
        card.least = px(s, "beast_card")

    def _hp(self, card, h):
        s, tr = card.scale, self.win.tr
        row = QHBoxLayout()
        row.setSpacing(nk.px(s, "between_x"))
        row.addWidget(nk.Elided(tr("resource.hp"), "line"), 1)
        for sign, command in ((nk.LEFT, "creature_damage"), (nk.RIGHT, "creature_heal")):
            a = card.buttons[command] = nk.arrow(sign, lambda c=command: self.run(c, cid=self.cid, amount=1))
            a.setFixedSize(nk.px(s, "arrow_w"), nk.px(s, "arrow_h"))
            row.addWidget(a)
        value = nk.label(num.of(h["hp"], h["hp_max"]) + (" +%d" % h["temp_hp"] if h["temp_hp"] else ""), "value")
        nk.paint(value, "tone", "danger" if h["down"] else "")
        row.addWidget(value)
        card.outer.addLayout(row)
        bar = Bar("hp")
        bar.setFixedHeight(px(s, "bar"))
        bar.put(h["hp"], h["hp_max"], self.lite.colors)
        card.outer.addWidget(bar)
        field = card.field("amount", "", lambda: self._amount(card, "creature_damage"), "0")
        card.line(field, ("damage", tr("card.damage"), lambda: self._amount(card, "creature_damage"), {"keep": True, "kind": "danger"}),
                  ("heal", tr("card.heal"), lambda: self._amount(card, "creature_heal"), {"keep": True}))

    def _amount(self, card, command):
        text = card.fields["amount"].text().strip()
        if not text.isdigit():
            return card.say(self.win.tr("card.not_a_number", text=text))
        return self.host.run(command, cid=self.cid, amount=int(text)) if int(text) else None

    def _mind(self, card, b):
        """Its actions and reactions; its pain; the morale of the hero where it counts for it."""
        tr, h, s = self.win.tr, b["head"], card.scale
        holder = QWidget()
        holder.setObjectName("card_inner")
        row = QHBoxLayout(holder)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(max(1, round(4 * s)))
        dots.fill(self, tr, row, b)
        for key, w in card.buttons.items():
            if key.startswith(("dot:", "react:")):
                w.setFixedWidth(nk.px(s, "square"))
        row.addStretch(1)
        card.outer.addWidget(holder)
        lamps = []
        for key, on, text in (("morale", h["morale_on"], tr("creature.morale_acts", n=num.signed(h["morale"])) if h["morale_on"] else tr("creature.morale")),
                              ("pain", h["pain_on"], tr("creature.pain"))):
            w = self._button(key + "_on", text, lambda k=key, v=not on: self.run("set_creature_mind", cid=self.cid, **{k: v}), tr("creature.%s_tip" % key))
            w.dress(lk.LAMP)
            w.setCheckable(True)
            w.setChecked(on)
            lamps.append(w)
        if h["pain_on"]:
            c = card.buttons["pain"] = np.Counter(lambda d: self.run("set_creature_pain", cid=self.cid, value=max(0, h["pain"] + d)), lambda _b: None)
            c.put(tr("creature.pain_now"), h["pain"], least=h["pain"] <= 0)
            c.set_scale(s)
            lamps[1] = c
            c.setToolTip(tr("creature.pain_tip"))
        card.line(*lamps)

    def _attacks(self, card, b):
        tr, s, run = self.win.tr, card.scale, self.host.run
        card.rule()
        for i, name, hit, dmg, tip in cv.attack_buttons(tr, b):
            row = QHBoxLayout()
            row.setSpacing(nk.px(s, "between_x"))
            card_hit, card_damage = cv.attack_cards(tr, self.win.session, b, i)
            if hit:
                a = self._button("hit:%d" % i, name, lambda n=i: self.throw(lambda: play.attack(self.win, run, self.cid, n)), tip, cp.PRIMARY)
                hc.attach(a, card_hit, sides=hc.UNDER)
            elif b["attack"]["attacks"][i]["spends"]:
                a = self._button("worked:%d" % i, name, lambda n=i: self.throw(lambda: play.worked(self.win, run, self.cid, n)), tr("creature.worked_tip"))
            else:
                a = nk.Elided(name, "line")
            a.setFixedWidth(round(NAME_W * s))
            number = nk.label(hit.rsplit(" ", 1)[-1] if hit else "", "value")
            number.setFixedWidth(round(HIT_W * s))
            row.addWidget(a)
            row.addWidget(number)
            if dmg:
                d = self._button("damage:%d" % i, dmg, lambda n=i: self.throw(lambda: play.damage(self.win, run, self.cid, n)), tr("creature.throw_tip"))
                hc.attach(d, card_damage, sides=hc.UNDER)
                d.setFixedWidth(round(HURT_W * s))
                row.addWidget(d)
            row.addWidget(nk.Elided(tip.split("\n")[0] if tip else "", "word"), 1)
            card.outer.addLayout(row)
        if not b["attack"]["attacks"]:
            card.note(tr("creature.no_attacks"))
        presses = [self._button("press:%s/%s" % (p["fid"], p["aid"]), cv.press_words(p),
                                lambda x=p: self.throw(lambda: play.press(self.win, run, self.cid, x)), p["text"]) for p in b["head"]["presses"]]
        for i in range(0, len(presses), 2):
            card.line(*presses[i:i + 2])

    def _statuses(self, card, b):
        """"On it": each status with its card, "+ Status"."""
        tr = self.win.tr
        card.rule()
        made = [nk.label(tr("status.on_hero_of"), "title")]
        for st in b["statuses"]:
            text = nb.status_text(st)
            w = self._button("status:" + st["id"], text if st["active"] else tr("creature.status_off", name=text),
                             lambda x=st["id"]: nb.status_card(self.win, self.host.run, self.cid, x, self.at_now()), st["note"])
            w.dress(lk.OPEN)
            w.mood = st["tone"] if st["active"] else ""
            made.append(w)
        plus = self._button("status_add", tr("layout.status.add"), self.add_status)
        plus.dress(lk.OPEN)
        made.append(plus)
        g = nk.Grid(3)
        g.set_scale(card.scale)
        for w in made:
            g.put(w)
        card.outer.addWidget(g)

    def at_now(self):
        return self.lite.parts["beasts"].cell(self.cid) or self.at

    def add_status(self):
        from wp.ui.status_add import open_status_add
        self.card.close()
        return open_status_add(self.win, cid=self.cid)


def open_card(lite, cid, at):
    one = BeastCard(lite, cid, at)
    card = nc.show(lite.win, one.fill, at)
    card.about = one
    return card
