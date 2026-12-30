"""The tab "Magic" of the new main screen (package 95.2, N3; the drawings ergo_magic.html, ux2_cast.html): the book of spells. Above the
strip star / 0 / I / II ... and what is chosen BEFORE a spell (metamagic, actions, the ticks of the abilities), then groups that fold: the
favourites, a group for every circle. A row: the name (its press opens the card), the distance, the throw, the damage, DC, mana, "Cast", the
small button "to another". A place without a number stays empty: the columns never move. "Unfold" = the former table over the whole window."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLineEdit, QScrollArea, QVBoxLayout, QWidget

from wp.app import catalog_spells as cs
from wp.app import catalog_words as cw
from wp.app import roll_line as rl
from wp.app import roll_lines as rls
from wp.app import roll_read as rr
from wp.app import roll_text as rt
from wp.app import spell_data as sd
from wp.app import spell_distance as sdi
from wp.app import spell_reach as sreach
from wp.app import spell_throws as spt
from wp.app import strikes as st
from wp.app import throw_rows as tw
from wp.app import ui_data
from wp.i18n import i18n
from wp.i18n import numbers as num
from wp.ui import cast_ui
from wp.ui import components as cp
from wp.ui import hero_memory as hm
from wp.ui import ns_card as nc
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import ns_parts as np
from wp.ui import quick_drag
from wp.ui import roll_copy as rc
from wp.ui import spell_damage_ui as spd
from wp.ui import spell_picture
from wp.ui import spell_status_ui as ssu
from wp.ui.tab_spells import SpellsPage

STAR, ALL = "star", "all"
LOVED, HIDDEN, FOLDED = "screen_spells_loved", "screen_spells_hidden", "screen_spells_folded"
ROMAN = ("0", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX")
WIDTHS = {"dist": 60, "hit": 38, "hurt": 52, "dc": 22, "mana": 32, "cast": 48, "other": 26}     # px at 100 %
HEADS = dict(WIDTHS, dist=46, hit=52)  # the words above the columns: "hit" needs more than its number
GAP, PICTURE = 6, 18                   # px at 100 %
TICKS, IN_LINE = 3, 2                  # the lamps of the abilities: so many in a row, so many beside metamagic
LEAST_ACTIONS = 3                      # the choice of the actions outside a fight
PERSON = "\u2192"


class NewSpells(SpellsPage):
    def __init__(self, block):
        super().__init__(block)
        self.view, self.rows_of, self.finding, self.part = QWidget(), {}, "", ALL
        self.meta, self.actions, self.show_hidden, self.picked = None, None, False, ""
        self.view.setObjectName("list_inner")
        self.col = QVBoxLayout(self.view)
        self.col.setContentsMargins(0, 0, 0, 0)
        self.switch = np.Strip(self.pick, "small")
        self.find = QLineEdit()
        self.find.setProperty("ns", "field")
        self.find.textChanged.connect(self.look_for)
        self.find.hide()
        self.before, self.tick_rows = QHBoxLayout(), nk.Grid(TICKS)
        self.lamps = {}
        self.meta_button, self.actions_button = nk.Button("", "b", look=lk.OPEN), nk.Button("", "b", look=lk.OPEN)
        self.meta_button.clicked.connect(lambda _=False: self.pick_meta())
        self.actions_button.clicked.connect(lambda _=False: self.pick_actions())
        for b in (self.meta_button, self.actions_button):
            self.before.addWidget(b, 1)
        self.inner = QWidget()
        self.inner.setObjectName("list_inner")
        self.lines = QVBoxLayout(self.inner)
        self.lines.setContentsMargins(0, 0, 0, 0)
        self.area = QScrollArea()
        self.area.setObjectName("list_area")
        self.area.setWidgetResizable(True)
        self.area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.area.setWidget(self.inner)
        self.low = QHBoxLayout()
        self.learn_button, self.find_button, self.wide_button = (nk.Button("", "b", look=lk.OPEN) for _word in ("learn", "find", "wide"))
        for b, do in ((self.learn_button, self.learn), (self.find_button, self.open_find), (self.wide_button, self.toggle_expand)):
            b.sign = lk.RIGHT
            b.clicked.connect(lambda _=False, f=do: f())
            self.low.addWidget(b, 1)
        self.col.addWidget(self.switch)
        self.col.addWidget(self.find)
        self.col.addLayout(self.before)
        self.col.addWidget(self.tick_rows)
        self.col.addWidget(self.area, 1)
        self.col.addLayout(self.low)
        if self.expand_button is not None:
            self.expand_button.hide()
        self.former = [self.ticks, self.summary, self.table, self.details, self.mode, self.circle, self.school, self.search] + list(self.buttons.values())
        self.layout().addWidget(self.view, 1)
        self.sync_expand()

    # ------------------------------------------------------------ which of the two is seen
    def sync_expand(self):
        super().sync_expand()
        if not hasattr(self, "former"):
            return
        whole = self.expanded()
        for w in self.former:
            if w is not None and not (whole and w in self.buttons.values()):
                w.setVisible(whole)
        if not whole:
            self.empty.hide()
        self.view.setVisible(not whole)

    def scale(self):
        return lk.INK["scale"]

    def pick(self, key):
        self.part = key
        self._fill()

    def open_find(self):
        on = self.find.isHidden()
        self.find.setVisible(on)
        nk.paint(self.find_button, "shown", on or None)
        self.find.clear()
        if on:
            self.find.setFocus()

    def look_for(self, text):
        self.finding = text.strip().lower()
        self._fill()

    def learn(self):
        """The catalog at the spells."""
        from wp.ui.page_window import open_page
        w = open_page(self.block.win, "catalogs")
        page = getattr(w, "page", None)
        if page is not None and hasattr(page, "open_kind"):
            page.open_kind("spells")
        return w

    # ------------------------------------------------------------ the content
    def show_data(self, tr, s):
        if self.expanded():
            super().show_data(tr, s)
            self.sync_expand()
            return
        if self._filling:
            return
        self._fill()
        self.sync_expand()

    def toggle_expand(self):
        super().toggle_expand()
        if self._tr is not None and self.session is not None and self.session.character is not None:
            self.show_data(self._tr, self.session)

    def loved(self):
        return tuple(hm.get(self.session, LOVED, ()) or ())

    def hidden(self):
        return tuple(hm.get(self.session, HIDDEN, ()) or ())

    def turned(self, key, one, on):
        hm.turned(self.block.win, key, one, on)
        self._fill()

    def _fill(self):
        tr, s, scale = self._tr, self.session, self.scale()
        if tr is None or s is None or s.character is None:
            return
        spells = [sp for _id, _name, _circle, _school, sp in sd.known_rows(s)]
        circles = sorted({sp.circle for sp in spells})
        away, loved = self.hidden(), self.loved()
        if self.part not in (ALL, STAR) and self.part not in [str(c) for c in circles]:
            self.part = ALL
        self.col.setSpacing(nk.px(scale, "between_y"))
        for lay in (self.low, self.before):
            lay.setSpacing(nk.px(scale, "between_x"))
        self.switch.put([(ALL, tr("ns.spells.all")), (STAR, "\u2605")] + [(str(c), ROMAN[c]) for c in circles], self.part)
        self.switch.set_scale(scale)
        self.find.setPlaceholderText(tr("ns.find"))
        self.find_button.setText(tr("ns.find"))
        self.learn_button.setText(tr("ns.spells.learn"))
        self.wide_button.setText(tr("tabs_page.expand"))
        self._before(tr, s, spells)
        cp.drop_focus(self.view) if self.find.isHidden() else None
        nk.clear(self.lines)
        self.lines.setSpacing(nk.px(scale, "between_y"))
        self.rows_of, self.headed = {}, False
        seen = [sp for sp in spells if (sp.spid in away) == self.show_hidden]
        if self.finding:
            self._group("", [sp for sp in seen if self.finding in sp.name.lower()], tr("ns.spells.none"))
        elif self.show_hidden:
            self._group("", seen, tr("ns.spells.none"))
        else:
            if self.part in (ALL, STAR):
                self._group(STAR, [sp for sp in seen if sp.spid in loved], tr("ns.spells.no_loved") if self.part == STAR else "")
            for c in circles:
                if self.part in (ALL, str(c)):
                    self._group(str(c), [sp for sp in seen if sp.circle == c and (self.part != ALL or sp.spid not in loved)])
        n = len([1 for sp in spells if sp.spid in away])
        if n or self.show_hidden:
            b = self._line(tr("ns.spells.back") if self.show_hidden else tr("ns.spells.hidden", n=n), lk.LEFT if self.show_hidden else lk.RIGHT)
            b.clicked.connect(lambda _=False: self._turn_hidden())
            self.rows_of["hidden"] = b
        self.lines.addStretch(1)

    def _turn_hidden(self):
        self.show_hidden = not self.show_hidden
        self._fill()

    def _line(self, text, sign):
        b = nk.Button(text, "b", look=lk.OPEN)
        b.sign = sign
        nk.paint(b, "left", True)
        self.lines.addWidget(b)
        return b

    def _before(self, tr, s, spells):
        """What is chosen before a spell; a hero without a metamagic feat has no such button."""
        found = {f.fid: f for f in sd.metamagic_feats(s)}
        if self.meta is not None and self.meta[0] not in found:
            self.meta = None
        self.meta_button.setVisible(bool(found))
        name = self.meta_name() if self.meta else "\u2014"
        self.meta_button.setText(tr("ns.spells.meta", name=name))
        nk.paint(self.meta_button, "shown", self.meta is not None or None)
        self._ticks(tr, s)
        self.actions_button.setVisible(bool(spells))
        self.actions_button.setText(tr("ns.spells.actions", n="\u2014" if self.actions is None else self.actions))
        nk.paint(self.actions_button, "shown", self.actions is not None or None)

    def _ticks(self, tr, s):
        """The abilities that go with the next cast ("+1 to the DC"), as lamps: the first two beside metamagic, the others under them."""
        for b in self.lamps.values():
            self.before.removeWidget(b)
        cp.drop_focus(self.tick_rows)
        self.tick_rows.clear()
        self.tick_rows.set_scale(self.scale())
        old, self.lamps, on = self.lamps, {}, tw.ticks_of(s)
        for b in old.values():
            b.hide()
            b.deleteLater()
        for i, (fid, aid, a, f) in enumerate(tw.active_ticks(s.character)):
            b = self.lamps[(fid, aid)] = nk.Button(a.name, "b", look=lk.LAMP)
            b.setCheckable(True)
            b.setChecked((fid, aid) in on)
            b.setToolTip(f.text.split("\n\n", 1)[-1])
            b.clicked.connect(lambda _=False, k=(fid, aid): (tw.toggle(s, *k), self._fill()))
            self.before.addWidget(b, 1) if i < IN_LINE else self.tick_rows.put(b)
        self.tick_rows.setVisible(len(self.lamps) > IN_LINE)

    def meta_name(self):
        f = next(f for f in sd.metamagic_feats(self.session) if f.fid == self.meta[0])
        return "%s +%d" % (f.title or f.fid, self.meta[1])

    def pick_meta(self):
        """The metamagic of the next cast; it is good for one."""
        s, tr, spells = self.session, self._tr, self.session.character.spells
        found = {}
        for sp in spells:
            for fid, up, name, _m in sd.metamagic_options(s, sp.spid):
                found[(fid, up)] = "%s +%d" % (name, up)

        def choose(value):
            self.meta = value
            self._fill()
        return nc.actions(self.block.win, self.meta_button, tr("ns.spells.meta_title"),
                          [("none", "\u2014", lambda: choose(None))] + [("%s:%d" % k, text, lambda k=k: choose(k)) for k, text in found.items()])

    def pick_actions(self):
        """How many actions the next cast takes; a dash = as the spell says."""
        def choose(n):
            self.actions = n
            self._fill()
        most = max(len(self.session.view("combat")["action_squares"]), LEAST_ACTIONS)
        return nc.actions(self.block.win, self.actions_button, self._tr("ns.spells.actions_title"),
                          [("own", self._tr("ns.spells.actions_own"), lambda: choose(None))] + [(str(n), str(n), lambda n=n: choose(n)) for n in range(int(most) + 1)])

    # ------------------------------------------------------------ a group and a row
    def _group(self, key, spells, none=""):
        tr, folded = self._tr, tuple(hm.get(self.session, FOLDED, ()) or ())
        if not spells:
            if none:
                self.lines.addWidget(nk.label(none, "word"))
            return
        if key:
            if key == STAR:
                text = tr("ns.spells.loved")
            else:
                can = ui_data.cast_offer(self.session, circle=0).get("cantrips") if key == "0" else None
                text = tr("ns.spells.circle0", cur=can[0], max=can[1]) if can else tr("ns.spells.circle", n=ROMAN[int(key)], count=len(spells))
            head = self._line(text, lk.RIGHT if key in folded else lk.DOWN)
            nk.paint(head, "shown", None if key in folded else True)
            head.clicked.connect(lambda _=False: self.turned(FOLDED, key, key not in folded))
            self.rows_of["group:" + key] = head
            if key in folded:
                return
        if not self.headed:                    # the words of the columns stand once
            self.lines.addWidget(self._head())
            self.headed = True
        for sp in spells:
            self.lines.addWidget(self._row(sp))

    def _cells(self, made, widths=WIDTHS):
        """One line of cells: the name takes the rest, the others have their columns."""
        scale, w = self.scale(), QWidget()
        w.setObjectName("list_inner")
        lay = QHBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(max(1, round(GAP * scale)))
        for key, thing in made:
            if key == "name":
                thing.setMinimumWidth(1)
                lay.addWidget(thing, 1)
                continue
            thing.setFixedWidth(max(1, round(widths[key] * scale)))
            lay.addWidget(thing)
        return w

    def _head(self):
        tr = self._tr
        return self._cells([("name", nk.Elided("", "word"))] + [(k, self._words(tr("ns.spells.col." + k) if k not in ("cast", "other") else "")) for k in WIDTHS], HEADS)

    def _words(self, text, tip=""):
        w = nk.Elided(text, "word")
        w.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        if tip:
            w.setToolTip(tip)
        return w

    def offer(self, sp):
        fid, up = self.meta or ("", None)
        return ui_data.cast_offer(self.session, spid=sp.spid, metamagic=fid, metamagic_up=up)

    def distance(self, sp):
        return sdi.shown(self._tr, self.session, sp)

    def why(self, o):
        return "" if o.get("refusal") is None else i18n.text_for(o["refusal"], self.block.win.lang() if self.block.win is not None else i18n.BASE)

    def _row(self, sp):
        tr, s, win = self._tr, self.session, self.block.win
        o, found = self.offer(sp), spt.labels(tr, s, sp.spid)
        moment = st.spell_now(tr, s, sp.spid)
        row = moment.hits[0].row if moment is not None else None
        kept = self.rows_of[sp.spid] = {}
        name = kept["name"] = nk.Button(sp.name, "b", look=lk.OPEN)
        name.sign = ""
        nk.paint(name, "left", True)
        side = max(1, round(PICTURE * self.scale()))
        picture = spell_picture.icon(s, sp.spid, side)
        if picture is not None:
            name.setIcon(picture)
        name.setToolTip(rls.spell_line(tr, s.character, sp))
        name.clicked.connect(lambda _=False: self.card(sp, name))
        name.asked.connect(lambda: self.card(sp, name))
        quick_drag.source(win, name, lambda _pos: quick_drag.cells(win, "spell", sp.spid))
        hit = hurt = None
        if row is not None and row["hit"]:
            hit = kept["hit"] = nk.Button(num.signed(row["to_hit"]) if row["to_hit"] else "+0", "b")
            hit.setToolTip(tr("ns.spells.hit_tip"))
            hit.clicked.connect(lambda _=False: self.throw_hit(sp))
        if found:
            hurt = kept["hurt"] = nk.Button(spt.dice(spt.groups(s.character, sp)[0]), "b")
            hurt.setToolTip("\n".join(x[1] for x in found))
            hurt.clicked.connect(lambda _=False: self.throw_hurt(sp, hurt))
            hurt.asked.connect(lambda: self.throw_hurt(sp, hurt, True))
        dc = str(o["spell_dc"]) if o.get("spell_dc") is not None and rls.save_words(tr, sp.save) is not None else ""
        why = self.why(o)
        do = kept["cast"] = nk.Button(tr("ns.spells.cast"), "b")
        do.setEnabled(not why)
        do.setToolTip(why or tr("ns.spells.cast_tip"))
        do.clicked.connect(lambda _=False: self.cast_now(sp))
        other = None
        if sreach.others(s, sp):
            other = kept["other"] = nk.Button(PERSON, "b", look=lk.OPEN)
            other.sign = ""
            other.setEnabled(not why)
            other.setToolTip(why or tr("ns.spells.other_tip"))
            other.clicked.connect(lambda _=False: self.press_others(sp, other))
        return self._cells([("name", name), ("dist", self._words(self.distance(sp), sp.range)), ("hit", hit or QWidget()), ("hurt", hurt or QWidget()),
                            ("dc", self._words(dc)), ("mana", self._words(self.price(o, sp), self.cost_text(tr, o))), ("cast", do), ("other", other or QWidget())])

    def price(self, o, sp):
        """Mana, the circle of the slot, or the charges it costs."""
        if o.get("refusal") is not None:
            return str(sd.plain_cost(self.session, sp))
        if o.get("other"):
            return str(o["other"][2])
        return ROMAN[int(o["slot"])] if o.get("slot") is not None else str(o["mana"])

    # ------------------------------------------------------------ the presses
    def _chosen(self):
        fid, up = self.meta or ("", None)
        out = dict({"metamagic": fid, "up": up} if fid else {}, **({"actions": self.actions} if self.actions is not None else {}))
        return out

    def _over(self, r):
        """What was chosen for one spell goes with it."""
        if r is not None and getattr(r, "ok", False) and (self.meta or self.actions is not None):
            self.meta = self.actions = None
            self._fill()
        return r

    def cast_now(self, sp):
        return self._over(cast_ui.cast(self.block.win, self.run, sp.spid, both=False, **self._chosen()))

    def press_others(self, sp, at):
        return self._over(cast_ui.others(self.block.win, self.run, sp.spid, at, **self._chosen()))

    def throw_hit(self, sp):
        """Only the roll to hit: it pays nothing."""
        tr, s = self._tr, self.session
        with rl.noted() as notes:
            moment = st.spell_now(tr, s, sp.spid)
            n = len(moment.hits)
            rows = [dict(h.row, name="%s %d/%d" % (h.row["name"], i + 1, n) if n > 1 else h.row["name"]) for i, h in enumerate(moment.hits)]
            text = rt.attack(tr, rows, rc.fmt(s), rc.attack_parts(s, True))
        rc.put(self.block.win, text, rc.short(sp.name, rows[0]["to_hit"]), rr.Press(rr.ATTACK, (rr.ATTACK, sp.spid), tuple(notes), name=sp.name))

    def throw_hurt(self, sp, at, ask=False):
        """The damage or the healing: it pays nothing; the right button = all its throws."""
        win, found = self.block.win, spt.labels(self._tr, self.session, sp.spid)
        if not ask or len(found) == 1:
            return spd.throw(win, self.run, sp.spid)
        return nc.actions(win, at, sp.name, [("hurt:%d" % c, words, lambda c=c: spd.throw(win, self.run, sp.spid, c)) for c, words, _t in found])

    # ------------------------------------------------------------ the card
    def card(self, sp, at):
        win, tr, s = self.block.win, self._tr, self.session
        self.select_spell(sp.spid)

        def fill(card):
            o = self.offer(sp)
            why = self.why(o)
            card.head(sp.name, "" if why else tr("ns.spells.mana", n=self.price(o, sp)))
            facts = [tr("tabs_page.spells.circle", n=sp.circle), self.school_word(tr, sp), cw.cast_time(tr, sp.casting_time), self.distance(sp),
                     cw.lasts(tr, s.character, sp.duration) if sp.duration else ""]
            card.note(nk.DOT.join(x for x in facts if x))
            card.note(rls.spell_line(tr, s.character, sp))
            for key, text in sd.card(sp):
                if key in ("range", "target", "area", "save", "sr", "components"):
                    card.note(tr("spell_card." + key, v=text))
            for text in ssu.linked_lines(tr, s, sp):
                card.note(text)
            if sp.upgrades:
                card.note(tr("tabs_page.spells.upgrades_taken", list=", ".join("%s (%d)" % (u.name, u.slots) for u in sp.upgrades)))
            card.note(sd.description(sp), "line")
            if why:
                card.note(tr("cast.refused", why=why))
            main = [("cast", tr("ns.spells.cast"), lambda: self.cast_now(sp), {"kind": "primary", "enabled": not why})]
            if sreach.others(s, sp):
                main.append(("other", tr("cast.other"), lambda: self.press_others(sp, at), {"enabled": not why}))
            card.line(*main)
            card.line(("copy", tr("tabs_page.spells.copy"), lambda: ssu.copy_text(self, sp)),
                      ("effect", tr("ns.spells.effect"), lambda: ssu.status_menu(self, sp.spid), {"enabled": bool(sd.status_rows(s, sp))}))
            loved, away = sp.spid in self.loved(), sp.spid in self.hidden()
            card.line(("love", tr("ns.spells.unlove" if loved else "ns.spells.love"), lambda: self.turned(LOVED, sp.spid, not loved)),
                      ("hide", tr("ns.spells.show" if away else "ns.spells.hide"), lambda: self.turned(HIDDEN, sp.spid, not away)))
            card.line(("upgrades", tr("tabs_page.spells.upgrades"), lambda: self.upgrades(sp.spid)),
                      ("edit", tr("tabs_page.spells.edit_spell"), lambda: self.edit_spell(sp.spid)))
            wheel = [("wheel", text, do) for text, do in quick_drag.entries(win, quick_drag.cells(win, "spell", sp.spid))[:1]]
            found = quick_drag.cells(win, "spell", sp.spid)
            if found:
                wheel.append(("circle", tr("wheel.to"), lambda: quick_drag.to_wheel(win, at, found[0])))
            card.line(*(wheel + [("picture", tr("spell_picture.choose"), lambda: spell_picture.choose(win, sp.spid, sp.name))]))
        return nc.show(win, fill, at)

    @staticmethod
    def school_word(tr, sp):
        key = "spell_school." + cs.school({"school": sp.school})
        return tr(key).lower() if tr(key) != key else sp.school

    def select_spell(self, spid):
        """What the keys and the former actions work on while the rows are seen."""
        self.picked = spid

    def selected(self):
        if self.expanded() or not hasattr(self, "former"):
            return super().selected()
        sp = next((x for x in self.session.character.spells if x.spid == self.picked), None)
        return None if sp is None else (sp.spid, sp.circle, sp.name, sp)
