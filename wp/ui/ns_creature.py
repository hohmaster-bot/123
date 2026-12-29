"""A creature on the new main screen (package 94 B.1): its page (its cell in the row of the menu: ns_strip.py): the same places as
those of the hero (header, resources, AC, saves and parameters, statuses, attacks, actions, tabs). NewCreature is the card of
wp/ui/creature_card.py laid out anew: the same buttons under the same keys, the same presses (wp/ui/creature_play.py)."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QScrollArea, QSizePolicy, QVBoxLayout, QWidget

from wp.app import creature_view as cv
from wp.app import roll_read as rr
from wp.i18n import numbers as num
from wp.ui.skins.sheet import Sheet
from wp.ui import auto_scale as asc
from wp.ui import components as cp
from wp.ui import creature_card as cc
from wp.ui import creature_dots as dots
from wp.ui import creature_play as play
from wp.ui import hover_card as hc
from wp.ui import layout_spec as ls
from wp.ui import ns_card as nc
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import ns_parts as np
from wp.ui import tube
from wp.ui.ns_res_rows import Press
from wp.ui.ns_strip import tl_words
from wp.ui.screen_blocks import SB

SPEC = ls.SPEC["screen_new"]
MOST = SPEC["px"]["creatures_most"]
TABS = ("skills", "gear", "abilities")
YOU, LOOK = SB["ac_you"], "\u25b2"
SAVES = 3


def frame(name, scale):
    f = Sheet()
    f.setObjectName("block")
    lay = QVBoxLayout(f)
    nk.margins(lay, scale)
    lay.setSpacing(nk.px(scale, "between_y"))
    f.part = name
    return f


class NewCreature(cc.CreatureCard):
    """The page: the blocks of the hero with the numbers of the creature."""

    def __init__(self, host, cid, size=cc.LARGE):
        super().__init__(host, cid, size)
        self.setObjectName("list_inner")

    @property
    def scale(self):
        return asc.number(self.session)

    def _button(self, key, text, do, tip="", kind=None):
        b = nk.Button(text, "b", kind if kind == cp.PRIMARY else cp.DANGER if cp.deletes(key) else "")
        b.setToolTip(tip)
        b.clicked.connect(lambda _=False: do())
        self.buttons[key] = b
        return b

    def refresh(self, *_):
        if self.body is not None:
            cp.drop_focus(self)
            self.body.hide()
            self.root.removeWidget(self.body)
            self.body.setParent(None)
            self.body.deleteLater()
        self.buttons, self.amount, self.parts = {}, None, {}
        self.body = QWidget()
        self.root.setContentsMargins(0, 0, 0, 0)
        self.root.addWidget(self.body)
        b, s = self.data(), self.scale
        out = QVBoxLayout(self.body)
        out.setContentsMargins(nk.px(s, "outer_x"), nk.px(s, "outer_y"), nk.px(s, "outer_x"), nk.px(s, "outer_x"))
        out.setSpacing(nk.px(s, "row_gap"))
        if b is None:
            out.addWidget(nk.label(self.tr_("creature.gone"), "line"))
            return
        bp = ls.breakpoint(int(self.win.width() / s), dict(ls.SPEC, breakpoints=SPEC["breakpoints"]))
        self.narrow = bool(bp.get("narrow_tabs"))
        out.addWidget(self._part("header", self._header, b))
        row = QHBoxLayout()
        row.setSpacing(nk.px(s, "col_gap"))
        out.addLayout(row, 1)
        left = self._part("resources", self._resources, b)
        left.setFixedWidth(round(bp["left"] * s))
        row.addWidget(left)
        middle = QWidget()
        col = QVBoxLayout(middle)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(nk.px(s, "row_gap"))
        cells = QHBoxLayout()
        cells.setSpacing(nk.px(s, "col_gap"))
        for name, fill in (("ac", self._ac), ("params", self._params)):
            f = self._part(name, fill, b)
            f.setMinimumWidth(1)
            if name == "ac" and not self.narrow:
                f.setFixedWidth(nk.px(s, "ac_block"))
            cells.addWidget(f, 0 if name == "ac" and not self.narrow else 1)
        col.addLayout(cells)
        col.addWidget(self._part("statuses", self._status_row, b))
        col.addWidget(self._part("attacks", self._attack_rows, b), 0 if self.narrow else 1)
        col.addWidget(self._part("actions", self._action_row, b))
        tabs = self._part("tabs", self._tabs_block, b)
        if self.narrow:                                 # no wide column at the right: the tabs stand below
            col.addWidget(tabs, 1)
            row.addWidget(middle, 1)
        else:
            middle.setFixedWidth(round(bp["center"] * s))
            row.addWidget(middle)
            row.addWidget(tabs, 1)

    def _part(self, name, fill, b):
        f = self.parts[name] = frame(name, self.scale)
        fill(b, f.layout())
        return f

    # ------------------------------------------------------------ the blocks
    def _header(self, b, lay):
        """The picture, whose page it is, and the common things of the fight."""
        h, tr, s, session = b["head"], self.tr_, self.scale, self.session
        row = QHBoxLayout()
        row.setSpacing(nk.px(s, "between_x"))
        lay.addLayout(row)
        self.picture = cc.picture_label(session, b, nk.px(s, "portrait"))
        self.picture.setToolTip(tr("creature.picture_tip"))
        self.picture.setCursor(Qt.PointingHandCursor)
        self.picture.mouseReleaseEvent = lambda _e: play.pick_picture(self.win, self.run, self.cid)
        row.addWidget(self.picture)
        names = QVBoxLayout()
        names.setSpacing(0)
        self.name = nk.Elided(h["name"], "title")
        kind = tr("creature.kind_companion" if h["tier"] == cv.COMPANION else "creature.kind_called")
        self.line = nk.Elided(cv.SEP.join(x for x in (kind, tr("bond.card", name=h["bond"]) if h["bond"] else "", cv.life_words(tr, h)) if x), "word")
        names.addWidget(self.name)
        names.addWidget(self.line)
        row.addLayout(names, 1)
        keeper, c = self.win.creatures, session.view("combat")
        fight = tr("fight.round", n=c["round"]) if c["in_combat"] else tr("creature.no_combat")
        row.addWidget(nk.label(fight, "line"))
        made = [("back", nk.LEFT + " " + tr("creature.to_hero"), lambda: keeper.show_creature(""), "")]
        if c["in_combat"]:
            made.append(("zero", tr("combat.zero"), lambda: self.run("tick"), cp.PRIMARY))
        made += [("fight", tr("combat.end" if c["in_combat"] else "combat.start"),
                  lambda on=c["in_combat"]: self.run("end_combat" if on else "start_combat"), ""),
                 ("log", tr("fight.title"), lambda: __import__("wp.ui.fight_log_window", fromlist=["x"]).open_log(self.win), "")]
        for key, text, do, kind in made:
            btn = self._button(key, text, do, kind=kind)
            btn.setFixedWidth(nk.px(s, "technique_button"))
            row.addWidget(btn)

    def _resources(self, b, lay):
        h, tr, s = b["head"], self.tr_, self.scale
        head = Press(lambda: self.hp_card(head))
        row = QHBoxLayout(head)
        row.setContentsMargins(0, 0, 0, 0)
        row.addWidget(nk.Elided(tr("resource.hp"), "line"), 1)
        for sign, n in ((nk.LEFT, -1), (nk.RIGHT, 1)):
            a = nk.arrow(sign, lambda k=n: self._step(k))
            a.setFixedSize(nk.px(s, "arrow_w"), nk.px(s, "arrow_h"))
            self.buttons["hp_minus" if n < 0 else "hp_plus"] = a
            row.addWidget(a)
        value = nk.label(tl_words((h["hp"], h["hp_max"])) + (" +%d" % h["temp_hp"] if h["temp_hp"] else ""), "value", Qt.AlignRight)
        nk.paint(value, "tone", "danger" if h["down"] else "")
        row.addWidget(value)
        head.setFixedHeight(nk.px(s, "res_row"))
        lay.addWidget(head)
        self.bar = cc.bar(self.win, h, cc.BAR_W)
        high = nk.px(s, "res_bar")
        self.bar.set_look(tube.FLAT, "big", dict(self.win.tokens, target=high), 16777215, high)
        self.bar.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.bar.setMinimumWidth(1)
        self.bar.setMaximumWidth(16777215)
        self.bar.setToolTip(tr("creature.bar_tip"))
        self.bar.clicked.connect(lambda _r="": play.set_hp(self.win, self.run, self.cid))
        lay.addWidget(self.bar)
        two = nk.Grid(2)
        two.set_scale(s)
        two.put(self._button("hp_damage", tr("resources.button.take_damage"), lambda: self.hp_card(self.buttons["hp_damage"], "creature_damage")))
        two.put(self._button("hp_heal", tr("creature.heal"), lambda: self.hp_card(self.buttons["hp_heal"], "creature_heal")))
        lay.addWidget(two)
        if h["balance_max"]:
            self._pair(lay, tr("resource.balance"), num.of(h["balance"], h["balance_max"]))
        self._mind(h, lay)
        lay.addStretch(1)

    def _mind(self, h, lay):
        """Package 95.4: two lamps, off at first; its own pain between arrows while it acts."""
        tr = self.tr_
        lay.addWidget(nk.line())
        for key, on, text in (("morale", h["morale_on"], tr("creature.morale_acts", n=num.signed(h["morale"])) if h["morale_on"] else tr("creature.morale")),
                              ("pain", h["pain_on"], tr("creature.pain"))):
            b = self._button(key + "_on", text, lambda k=key, v=not on: self.run("set_creature_mind", cid=self.cid, **{k: v}), tr("creature.%s_tip" % key))
            b.dress(lk.LAMP)
            b.setCheckable(True)
            b.setChecked(on)
            lay.addWidget(b)
        if h["pain_on"]:
            c = self.buttons["pain"] = np.Counter(lambda d: self.run("set_creature_pain", cid=self.cid, value=max(0, h["pain"] + d)), lambda _b: None)
            c.put(tr("creature.pain_now"), h["pain"], least=h["pain"] <= 0)
            c.set_scale(self.scale)
            lay.addWidget(c)

    def _pair(self, lay, name, value):
        row = QHBoxLayout()
        row.addWidget(nk.Elided(name, "line"), 1)
        row.addWidget(nk.label(value, "line", Qt.AlignRight))
        lay.addLayout(row)

    def _step(self, n):
        return self.run("creature_heal" if n > 0 else "creature_damage", cid=self.cid, amount=1)

    def hp_card(self, at, only=""):
        """How much: a number and what is done with it (Enter = the first one)."""
        tr = self.tr_

        def fill(card):
            h = self.data()["head"]
            card.head(tr("resource.hp"), tl_words((h["hp"], h["hp_max"])))
            ways = [c for c in (("creature_damage", tr("card.damage")), ("creature_heal", tr("card.heal"))) if only in ("", c[0])]
            card.outer.addWidget(card.field("amount", "", lambda: self._amount(card, ways[0][0]), "0"))
            card.line(*[(c, text, lambda c=c: self._amount(card, c), {"keep": True, "kind": cp.PRIMARY if i == 0 else ""})
                        for i, (c, text) in enumerate(ways)])
            if not only:
                card.button("set", tr("card.set"), lambda: play.set_hp(self.win, self.run, self.cid))
            if not self.win.quiet:
                card.fields["amount"].setFocus()
        return nc.show(self.win, fill, at)

    def _amount(self, card, command):
        text = card.fields["amount"].text().strip()
        if not text.isdigit():
            card.say(self.tr_("card.not_a_number", text=text))
            return None
        card.close()
        return self.run(command, cid=self.cid, amount=int(text)) if int(text) else None

    def _title(self, lay, *words):
        row = QHBoxLayout()
        row.setSpacing(nk.px(self.scale, "between_x"))
        for text, ns in words:
            row.addWidget(nk.label(text, ns), 1 if len(words) == 1 else 0)
        if len(words) > 1:
            row.addStretch(1)
        lay.addLayout(row)

    def _ac(self, b, lay):
        tr, d, s = self.tr_, b["defence"], self.scale
        lay.setSpacing(max(1, round(3 * s)))
        self._title(lay, (tr("ac.short"), "title"))
        pair, side = QHBoxLayout(), QVBoxLayout()
        pair.setSpacing(nk.px(s, "ac_side_gap"))
        side.setSpacing(nk.px(s, "between_y"))
        grid = nk.Grid(cc.SIDE)
        grid.set_scale(s)
        self.cells = {}
        for n in range(cc.SIDE * cc.SIDE):
            cid = str(n + 1)
            cell = nk.Cell()
            cell.setFixedHeight(nk.px(s, "cell"))
            if cid == YOU:
                cell.put(LOOK, b["head"]["name"])
                nk.paint(cell.word, "tone", "warn")
                nk.paint(cell.value, "ns", "title")
            else:
                own = d["ac_cells"].get(cid)
                cell.put("", num.plain(own) if own is not None else "\u2014")
                hc.attach(cell, cv.side_tip(tr, b, cid) if cid in d["ac_cells"] else None, grid)
            self.cells[cid] = cell
            grid.put(cell)
        for key in ("flat_footed", "touch"):
            c = nk.Cell()
            c.put(tr("ac.cell." + key), num.plain(d[key]) if d[key] is not None else "\u2014")
            c.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
            c.setFixedSize(nk.px(s, "ac_side"), nk.px(s, "ac_side_h"))
            side.addWidget(c)
        pair.addWidget(grid, 1)
        pair.addLayout(side)
        lay.addLayout(pair)

    def _params(self, b, lay):
        """The saves and CMB are thrown (left), the CMD and the speed are read."""
        tr, d, s = self.tr_, b["defence"], self.scale
        lay.setSpacing(max(1, round(3 * s)))
        self._title(lay, (tr("params.title"), "title"))
        grid = nk.Grid(cc.SIDE)
        grid.set_scale(s)
        rows = [("save:" + k, name, n, lambda k=k: play.save(self.win, self.run, self.cid, k)) for k, name, n in cv.save_buttons(tr, b)][:SAVES]
        rows += [("", "", "", None)] * (SAVES - len(rows))
        cmb = b["attack"]["cmb"]
        rows.append(("cmb", tr("number.short.cmb"), num.signed(cmb), lambda: play.cmb(self.win, self.run, self.cid)) if cmb is not None else ("", "", "", None))
        rows.append(("", tr("number.short.cmd") if d["cmd"] is not None else "", num.plain(d["cmd"]) if d["cmd"] is not None else "", None))
        own = list(b["attack"]["speeds"].values())
        speeds = [x for x in cv.speed_words(tr, b).split(", ") if x]
        rows.append(("", tr("number.short.speed") if speeds else "", num.plain(own[0]) if len(own) == 1 else " / ".join(num.plain(n) for n in own), None))
        for key, word, value, do in rows:
            cell = nk.Cell(do)
            cell.setFixedHeight(nk.px(s, "cell"))
            cell.put(word, value)
            nk.paint(cell, "look", lk.ACT if do is not None else None)
            cell.setToolTip(tr("creature.throw_tip") if do is not None else "")
            if key:
                self.buttons[key] = cell
                cell.click = do
            grid.put(cell)
        cell.setToolTip("\n".join(speeds))
        lay.addWidget(grid)
        lay.addStretch(1)

    def _status_row(self, b, lay):
        from wp.ui import ns_beasts as nb
        tr = self.tr_
        grid = nk.Grid()
        grid.set_scale(self.scale)
        grid.put(nk.label(tr("status.on_hero_of"), "title"))
        for st in b["statuses"]:
            text = nb.status_text(st)
            made = grid.put(self._button("status:" + st["id"], text if st["active"] else tr("creature.status_off", name=text),
                                  lambda x=st: nb.status_card(self.win, self.run, self.cid, x["id"], self.buttons["status:" + x["id"]]), st["note"]).dress(lk.OPEN))
            made.mood = st["tone"] if st["active"] else ""
        plus = self._button("status_add", tr("layout.status.add"), self.add_status)
        plus.dress(lk.OPEN)
        grid.put(plus)
        lay.addWidget(grid)

    def _attack_rows(self, b, lay):
        """One row for each attack: the name = the throw to hit, the number, the damage, the words."""
        tr, s = self.tr_, self.scale
        self._title(lay, (tr("ns.tab.attacks"), "title"))
        for i, name, hit, dmg, tip in cv.attack_buttons(tr, b):
            row = QHBoxLayout()
            row.setSpacing(nk.px(s, "between_x"))
            card_hit, card_damage = cv.attack_cards(tr, self.session, b, i)
            wide = nk.px(s, "technique_button")
            spends = b["attack"]["attacks"][i]["spends"]
            if hit:
                a = self._button("hit:%d" % i, name, lambda n=i: play.attack(self.win, self.run, self.cid, n), tip, kind=cp.PRIMARY)
                hc.attach(a, card_hit, sides=hc.UNDER)
            elif spends:
                a = self._button("worked:%d" % i, name, lambda n=i: play.worked(self.win, self.run, self.cid, n), tr("creature.worked_tip"))
            else:
                a = nk.Elided(name, "line")
            a.setFixedWidth(wide)
            number = nk.label(hit.rsplit(" ", 1)[-1] if hit else "", "value", Qt.AlignRight)
            number.setFixedWidth(nk.px(s, "hit"))
            row.addWidget(a)
            row.addWidget(number)
            if dmg:
                d = self._button("damage:%d" % i, dmg, lambda n=i: play.damage(self.win, self.run, self.cid, n), tr("creature.throw_tip"))
                hc.attach(d, card_damage, sides=hc.UNDER)
                d.setFixedWidth(wide)
                row.addWidget(d)
            row.addWidget(nk.Elided(tip.split("\n")[0] if tip else "", "word"), 1)
            lay.addLayout(row)
        if not b["attack"]["attacks"]:
            lay.addWidget(nk.label(tr("creature.no_attacks"), "word"))
        for name, value in b["attack"]["other"]:
            self._note(lay, "%s: %s" % (name, value) if name else value)
        lay.addStretch(1)

    def _action_row(self, b, lay):
        """Its actions and reactions as squares, its row of attacks, the buttons of the owner's mode."""
        h, tr, s = b["head"], self.tr_, self.scale
        row = QHBoxLayout()
        row.setSpacing(nk.px(s, "between_x"))
        dots.fill(self, tr, row, b)
        for key, btn in self.buttons.items():
            if key.startswith(("dot:", "react:")):
                btn.setFixedWidth(nk.px(s, "square"))
        row.addStretch(1)
        if h["attacks_made"]:
            r = self._button("row", tr("creature.row", n=h["attacks_made"], penalty=h["penalty"]),
                             lambda: self.run("set_creature_row", cid=self.cid, count=0), tr("creature.row_tip"))
            r.setFixedWidth(nk.px(s, "technique_button"))
            row.addWidget(r)
        lay.addLayout(row)
        last = rr.of_creature(tr, self.session, self.cid)
        if last:
            lay.addWidget(nk.Elided(last, "line"))
        if h["presses"]:
            grid = nk.Grid()
            grid.set_scale(s)
            for p in h["presses"]:
                grid.put(self._button("press:%s/%s" % (p["fid"], p["aid"]), cv.press_words(p),
                                      lambda x=p: play.press(self.win, self.run, self.cid, x), p["text"]))
            lay.addWidget(grid)

    def _tabs_block(self, b, lay):
        tr, s = self.tr_, self.scale
        self.tab = self.tab if self.tab in TABS else TABS[0]
        head = nk.Grid(len(TABS))
        head.set_scale(s)
        for t in TABS:
            btn = self._button("tab:" + t, tr("creature.tab_new." + t), lambda k=t: self.show_tab(k), kind=cp.SEGMENT)
            btn.setCheckable(True)
            btn.setChecked(t == self.tab)
            head.put(btn)
        lay.addWidget(head)
        page = QWidget()
        page.setObjectName("list_inner")
        inner = QVBoxLayout(page)
        inner.setContentsMargins(0, 0, 0, 0)
        {"skills": self._skill_grid, "gear": self._gear, "abilities": self._ability_list}[self.tab](b, inner)
        inner.addStretch(1)
        area = QScrollArea()
        area.setObjectName("list_area")
        area.setWidgetResizable(True)
        area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        area.setWidget(page)
        lay.addWidget(area, 1)
        lay.addWidget(self._foot(b))

    def _skill_grid(self, b, lay):
        grid = nk.Grid(2)
        grid.set_scale(self.scale)
        for i, (name, n) in enumerate(b["skills"]):
            grid.put(self._button("skill:%d" % i, "%s %s" % (name, num.signed(n)), lambda k=i: play.skill(self.win, self.run, self.cid, k),
                                  self.tr_("creature.throw_tip")))
        lay.addWidget(grid)
        if not b["skills"]:
            self._note(lay, self.tr_("creature.no_skills"))

    def _gear(self, b, lay):
        """What it wears and holds, its layers of defence."""
        tr = self.tr_
        if b["head"]["gear"] or b["head"]["things"]:
            self._things(b, lay)
        if b["companion"] is not None:
            things = "" if b["head"]["gear"] else ", ".join(name for _i, name, on in b["companion"]["inventory"] if on)
            self._note(lay, tr("creature.wears", things=things) if things else "")
            self._note(lay, b["companion"]["proficiency"])
        self._note(lay, cv.held_words(tr, b), "row_label")
        for name, value in b["defence"]["other"]:
            self._note(lay, "%s: %s" % (name, value) if name else value)
        self._note(lay, b["notes"])
        if not lay.count():
            self._note(lay, tr("creature.no_gear"))

    def _ability_list(self, b, lay):
        """The abilities alone: what it wears has its own tab here."""
        self._abilities(dict(b, head=dict(b["head"], gear=False, things=()), companion=None, notes=""), lay)

    def _foot(self, b):
        """The same buttons on two equal columns."""
        made, before = super()._foot(b), dict(self.buttons)
        grid = nk.Grid(2)
        grid.set_scale(self.scale)
        for key in ("edit", "template", "switch", "apart", "follow", "remove"):
            if key in before:
                if cp.deletes(key):                # in a row of its own
                    grid.next_row()
                    grid.put(before[key], place=1)
                    continue
                grid.put(before[key])
        made.deleteLater()
        return grid


class NewPage(QWidget):
    """The page in the place of the sheet; the same names as wp/ui/creature_strip.py CreaturePage."""

    def __init__(self, keeper):
        super().__init__()
        self.keeper, self.win, self.card = keeper, keeper.win, None
        self.setObjectName("board")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        lay.addWidget(self.scroll)

    def show_card(self, cid):
        if self.card is None or self.card.cid != cid:
            self.card = NewCreature(self.keeper.host, cid)
            self.scroll.setWidget(self.card)
        else:
            self.card.refresh()
        for name, key in (("back", "back"), ("zero", "zero"), ("start", "fight"), ("log", "log")):
            setattr(self, name, self.card.buttons.get(key))
