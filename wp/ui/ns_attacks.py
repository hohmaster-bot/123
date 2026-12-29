"""The attacks of the new main screen (package 94 B.7, 94B: ux4 V1, ux5 K7): the row of the class mechanism (ns_class_row.py), a line, the
row "how I strike" (the stance, the mode of the next attack, back to "Usual" after a strike), then one row for each weapon: the
button that throws the hit and the damage, the hit, the button of the damage alone, the crit; the arrow unfolds the techniques of
this weapon under it (ns_techniques.py). The tabs "Techniques" and "Abilities" are filled by ns_abilities.py. Nothing is counted here:
the rows are those of wp/app/attack_rows.py, main_rows.py and class_row.py, the presses those of roll_copy.py."""
from PySide6.QtWidgets import QFrame, QHBoxLayout, QSizePolicy, QVBoxLayout, QWidget

from wp.app import attack_rows as ar
from wp.app import class_row as cr
from wp.app import icons as ic
from wp.app import main_facts as mf
from wp.app import main_rows as mr
from wp.app import number_cards as nc
from wp.app import press_data as pd
from wp.app import quick_cells as qc
from wp.app import quick_more as qm
from wp.app import roll_text as rt
from wp.app import strikes as st
from wp.app import style_pick
from wp.app import throw_rows as tw
from wp.ui import attack_list as al
from wp.ui import components as cp
from wp.ui import hover_card as hc
from wp.ui import icons as ui_icons
from wp.ui import ns_abilities as nab
from wp.ui import hero_memory as hm
from wp.ui import ns_class_row as ncr
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import ns_parts as np
from wp.ui import ns_techniques as nt
from wp.ui import quick_drag
from wp.ui import roll_copy as rc
from wp.ui import run_action as act
from wp.ui import stance_pick
from wp.ui.blocks import Block
from wp.ui.ns_after import COL, EXTRA, HIT, READ, READ_W, AfterStrike

ATTACKS, MANEUVERS, ABILITIES = TABS = ("attacks", "maneuvers", "abilities")
PLAIN = "attack"                       # the common technique "Attack"
WAYS = (pd.AIMED, pd.AGGRESSIVE)
WAY, MECH = "way:", "mech:"
LEAST_ROWS = 2
UNFOLDED = "screen_unfolded"            # the weapons whose techniques are open (hero_memory.py)
NAME, HIT_ALONE, DROP = "name", "hit_alone", "drop"
DRAWN = 274                            # px at 100 %: the height of the block in the drawing, until the board has placed it
MOST_EXTRAS = 2                        # small buttons beside the crit; more = a line of their own


class Inner(QWidget):
    """The scrolled part: its width gives the width of the four columns."""

    def __init__(self, resized):
        super().__init__()
        self.setObjectName("list_inner")
        self.resized = resized

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.resized()


class AttacksBlock(AfterStrike, Block):
    def __init__(self, combat):
        QFrame.__init__(self, combat)
        self.pid, self.combat, self.strip, self.win = "attacks", combat, False, None
        self.setObjectName("block")
        self.box = QVBoxLayout(self)
        self.refreshed, self.stale = 0, True
        self.tab, self.chosen, self.hidden_view = ATTACKS, PLAIN, False
        self.session = self._tr = self.moment = None
        self.rows, self.scaled, self.sized = (), 1.0, []
        self.with_what = None                  # the weapon of the common maneuvers: the one that struck last
        self.head = QHBoxLayout()
        self.head.setContentsMargins(0, 0, 0, 0)
        self.tabs = {}
        for t in TABS:
            b = self.tabs[t] = nk.Button("", "b", look=lk.TAB)
            b.setCheckable(True)
            b.setSizePolicy(b.sizePolicy().Policy.Fixed, b.sizePolicy().Policy.Fixed)
            b.clicked.connect(lambda _=False, x=t: self.show_tab(x))
            self.head.addWidget(b)
        self.head.addStretch(1)
        self.head.addWidget(self.ac_field())
        self.series_word = nk.label("", "word")
        self.series = np.Strip(lambda n: self.run("set_iterative_count", n=n), "small")
        self.series.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.head.addWidget(self.series_word)
        self.head.addWidget(self.series)
        self.box.addLayout(self.head)
        self.inner_widget = Inner(self._widths)
        self.lay = QVBoxLayout(self.inner_widget)
        self.lay.setContentsMargins(0, 0, 0, 0)
        self.box.addWidget(self.scrolling(self.inner_widget, nk.high(LEAST_ROWS)), 1)
        self.widgets, self.mechs, self.techniques = {}, {}, {}

    # ------------------------------------------------------------ the sizes
    def here(self):
        return bool(self.rows or self.mechs or self.techniques or self.widgets)

    def content_width(self):
        return 1

    def set_scale(self, scale, _tight=False):
        self.scaled = self.scale = scale
        nk.margins(self.box, scale)
        self.box.setSpacing(nk.px(scale, "between_y"))
        self.lay.setSpacing(nk.px(scale, "between_y"))
        self.head.setSpacing(max(1, round(4 * scale)))
        self.series.set_scale(scale)
        for b, w in zip(self.tabs.values(), nk.px(scale, "tab")):
            b.setFixedWidth(w)
        self._series_width()
        for g in self.findChildren(nk.Grid):
            g.set_scale(scale)
        self._widths()
        self.stale = True

    def _series_width(self):
        """44 px each; a narrow block gives them what the tabs leave; the word goes first."""
        n, gap = len(self.series.parts), self.head.spacing()
        if not n:
            return
        left = self.width() - 2 * nk.px(self.scaled, "pad_x") - sum(b.width() + gap for b in self.tabs.values() if not b.isHidden()) - 2 * gap - self.ac_width()
        want = n * nk.px(self.scaled, "series_w") + 2 * 6
        self.series_word.setVisible(left >= want + self.series_word.sizeHint().width() + gap)
        self.series.setFixedWidth(max(1, min(want, left)))

    def set_gap(self, _gap):
        self.set_scale(self.scaled)

    def set_fold(self, fold, one_row):
        pass

    def _widths(self):
        self._series_width()
        gap = nk.px(self.scaled, "between_x")
        bar = self.area.verticalScrollBar()                    # the room of the block, not of the content: fixed widths would hold it open
        room = self.room(self.width()) - (bar.sizeHint().width() if bar.isVisible() else 0)
        col = max(1, (room - 3 * gap) // 4)
        drop, small = nk.px(self.scaled, "drop"), max(1, round(4 * self.scaled))
        size = {COL: col, NAME: col, DROP: drop, HIT: nk.px(self.scaled, "hit"), HIT_ALONE: nk.px(self.scaled, "hit") + drop + gap, "modes3": 3 * col + 2 * gap, "modes2": 2 * col + gap, EXTRA: 2 * nk.px(self.scaled, "series_w") + small, READ: round(READ_W * self.scaled)}
        for w, kind in self.sized:
            nk.fit(w, size[kind])

    def _size(self, w, kind):
        self.sized.append((w, kind))
        return w

    # ------------------------------------------------------------ the content
    def run(self, command, **params):
        return self.combat.run(command, **params)

    def tr(self, key, **params):
        return self._tr(key, **params)

    def show_tab(self, tab):
        self.tab, self.hidden_view = tab, False
        self.show_rows(self._tr, self.session)
        self.changed()

    def show_hidden(self, on):
        self.hidden_view = bool(on)
        self.show_rows(self._tr, self.session)
        self.changed()

    def hidden(self, oid, iid=""):
        ch = self.session.character
        if iid:
            it = next((i for i in ch.items if i.iid == iid), None)
            return it is not None and oid in it.hidden_techniques
        return oid in ch.hidden_techniques

    def show_rows(self, tr, session):
        self._tr, self.session, self.win = tr, session, self.combat.win
        cp.drop_focus(self.inner_widget)
        nk.clear(self.lay)
        self.widgets, self.mechs, self.techniques, self.sized, self.lit_row = {}, {}, {}, [], False
        if session is None or session.character is None or self.win is None:
            self.rows = ()
            return
        self.rows = ar.rows(session)
        self.moment = st.shown(tr, session)
        self.ability_groups = nab.groups(session, tr)
        if not self.ability_groups and self.tab == ABILITIES:
            self.tab = ATTACKS
        for t, b in self.tabs.items():
            b.setText(tr("ns.tab." + t))
            b.setChecked(t == self.tab)
        self.tabs[ABILITIES].setVisible(bool(self.ability_groups))
        self.show_ac()
        self._show_series()
        {ATTACKS: self._attacks, MANEUVERS: lambda: nab.maneuvers(self), ABILITIES: lambda: nab.abilities(self)}[self.tab]()
        self.lay.addStretch(1)
        self.set_scale(self.scaled)

    def grid(self):
        g = nk.Grid()
        g.set_scale(self.scaled)
        self.lay.addWidget(g)
        return g

    def _show_series(self):
        self.series.setVisible(bool(self.rows))
        self.series_word.setText(self.tr("way.series"))
        if self.rows:
            values, now = ar.series(self.session)
            self.series.put([(i, mr.signed(v)) for i, v in enumerate(values)], now)
            for b in self.series.parts.values():
                b.setToolTip(self.tr("attack.series_tip"))

    # ------------------------------------------------------------ the switches
    def mech_button(self, m, grid):
        """A switch or a button of an ability in the row of the actions."""
        b = ncr.lamp(m.name, m.on, m.why, lk.DOWN if m.kind in (mr.STANCE, mr.FAMILY) and not nt.only(m) else "")
        b.setToolTip("\n".join(x for x in (m.tip, m.why if m.why not in m.tip else "") if x))
        b.clicked.connect(lambda _=False: self.press_mech(m, b))
        b.asked.connect(lambda: nt.mech_card(self, m, b))
        if m.kind == mr.PRESS and not m.sid:
            b.setCheckable(False)
            b.dress(lk.ACT)
        grid.put(b)
        self.mechs[m.key] = b
        return b

    def press_mech(self, m, at=None):
        if m.kind in (mr.STANCE, mr.FAMILY):
            if at is not None:
                at.setChecked(m.on)
            return self.choose(m, nt.only(m)) if nt.only(m) else nt.options_card(self, m, at)
        if m.kind == mr.STRIKE:
            return self.run("remove_status" if m.on else "activate_status", sid=m.sid)
        f, a = tw.active(self.session, m.fid, m.aid)
        r, text = act.use_active(self.win, self.run, m.fid, m.aid, qc.active_hover(self.session, f, a), m.name)
        if text:
            self.win.status(text)
        if at is not None and (r is None or not r.ok):
            at.setChecked(m.on)
        return r

    def choose(self, m, option):
        """One of several: the others of the family go off in the same step."""
        if m.kind == mr.STANCE:
            return stance_pick.take(self.win, self.run, option.fid or option.key or None)
        off = tuple(x.sid for o in m.options if o.on and o.key != option.key for x in mf.running(self.session.character, o.sid))
        if not option.key or option.on:
            off = tuple(x.sid for o in m.options if o.on for x in mf.running(self.session.character, o.sid))
            return self.run("switch_one", off=off) if off else None
        return self.run("switch_one", off=off, fid=option.fid, aid=option.aid)

    # ------------------------------------------------------------ the tab "Attacks"
    @staticmethod
    def is_common(m, mine):
        """A technique of the player without a weapon group that works with every weapon: it stands on the tab "Techniques"."""
        return m["kind"] == "maneuver" and m["weapon"] and not m["of_group"] and bool(m["rows"]) and mine <= set(m["records"])

    def _attacks(self):
        """From the top (ux5 K7): what is on around the hero, a line, how I strike, the weapons right under it."""
        tr, attacks = self._tr, [r for r in self.rows if r["kind"] in ("attack", "off")]
        modes = (PLAIN,) + tuple(WAY + w for w in WAYS)
        away = ["mech:" + c.key for c in list(cr.cells(self.session, tr)) + ncr.extras(self) if self.hidden("mech:" + c.key)]
        stance = mr.stance(self.session, tr)
        away += ["mech:stance"] if stance is not None and self.hidden("mech:stance") else []
        gone = [k for k in modes[1:] if self.hidden(k)]
        lost = [r for r in attacks if r["kind"] == "attack" and self.hidden(*self.key_of(r))]
        if self.hidden_view:
            return self._hidden_things(away, gone, lost)
        g = self.grid()
        if ncr.fill(self, g):
            self.lay.addWidget(nk.line())
        else:
            g.hide()
        if self.chosen not in modes or self.chosen in gone:
            self.chosen = PLAIN
        if attacks:
            self.lay.addWidget(ncr.strike_row(self, modes))
        self.area_least = nk.high((2 if g.things else 1) + min(LEAST_ROWS, len(attacks) - len(lost))) + (nk.PX["between_y"] + 1 if g.things else 0)      # the weapons are never pushed out of sight
        shown = [r for r in self.rows if r["kind"] == "attack" and r not in lost]
        self.rows_left = self._rows_left(bool(g.things), len(attacks) - len(lost) + bool(away or gone or lost))
        for r in shown:
            i = self.rows.index(r)
            self._weapon(r)
            for off in ar.offs(self.rows, i):
                self._weapon(off, r["id"])
        if self.moment is not None and not self.lit_row:
            self._other_moment()
        if away or gone or lost:
            self.hidden_cell(self.grid(), len(away) + len(gone) + len(lost))

    def _rows_left(self, row, weapons):
        """How many rows of unfolded techniques fit under the weapons."""
        step = nk.px(self.scaled, "button") + nk.px(self.scaled, "between_y")
        high = self.height() if self.height() > 4 * step else round(DRAWN * self.scaled)
        self.high_used = high
        return max(1, (high - 2 * nk.px(self.scaled, "pad_y")) // step - 2 - weapons - (1 if row else 0) - 1)

    def arranged(self):
        """The board gave the block its height: other numbers of rows fit now."""
        if self.tab == ATTACKS and any("fold" in w for w in self.widgets.values()) and self.height() != getattr(self, "high_used", 0):
            self.show_rows(self._tr, self.session)

    def _hidden_things(self, away, gone, lost):
        tr, g = self._tr, self.grid()
        names = {"mech:" + c.key: c.name for c in list(cr.cells(self.session, tr)) + ncr.extras(self)}
        for key in away:
            self.back_button(g, key, names.get(key) or tr("main.switch." + key[len(MECH):]))
        for key in gone:
            self.back_button(g, key, tr("way.%s.short" % key[len(WAY):]))
        for r in lost:
            self.back_button(g, self.key_of(r)[0], qm.attack_name(tr, r), self.key_of(r)[1])
        self.back_cell(g)

    def hidden_cell(self, g, n):
        """"Hidden . 2 >" in the last cell of the row."""
        b = self.techniques["hidden"] = nk.Button(self.tr("ns.hidden", n=n), "b", look=lk.OPEN)
        b.sign = lk.RIGHT
        b.clicked.connect(lambda _=False: self.show_hidden(True))
        g.put(b, place=nk.PX["grid"] - 1)
        return b

    def back_button(self, g, key, name, iid=""):
        b = self.techniques["back:" + key] = nk.Button(name + " \u21a9", "b")
        b.setToolTip(self.tr("ns.bring_back"))
        b.clicked.connect(lambda _=False: self.hide_it(key, iid, False))
        g.put(b)

    def back_cell(self, g):
        b = self.techniques["shown"] = nk.Button(self.tr("card.back"), "b", look=lk.OPEN)
        b.sign = lk.LEFT
        b.clicked.connect(lambda _=False: self.show_hidden(False))
        g.put(b, place=nk.PX["grid"] - 1)

    def hide_it(self, key, iid, on):
        r = self.run("hide_technique", oid=key, iid=iid, on=on)
        return r

    def pick(self, key):
        self.chosen = key
        self.show_rows(self._tr, self.session)
        self.changed()

    # ------------------------------------------------------------ a weapon
    def key_of(self, r):
        """Where its own hiding is kept: at the thing, or at the hero for the bare hands and the natural attacks."""
        own = any(i.iid == r["weapon"] for i in self.session.character.items)
        return ("attack", r["weapon"]) if own else ("attack:" + r["id"], "")

    def own_techniques(self, rid):
        mine = {r["id"] for r in self.rows if r["kind"] == "attack"}
        return [m for m in self.rows if m["kind"] == "maneuver" and m["weapon"] and m["rows"] and rid in m["records"]
                and not self.is_common(m, mine)]

    def shown_row(self, r):
        """The row with the numbers of the chosen mode."""
        return st.rows_of(self._tr, self.session, r["id"], way=pd.AIMED)[0] if self.chosen == WAY + pd.AIMED else r

    def _weapon(self, r, first=""):
        tr, off = self._tr, r["kind"] == "off"
        rid = first or r["id"]
        shown = r if off else self.shown_row(r)
        line = QHBoxLayout()
        line.setContentsMargins(0, 0, 0, 0)
        line.setSpacing(nk.px(self.scaled, "between_x"))
        self.lay.addLayout(line)
        mine = [] if off else self.own_techniques(rid)
        name = qm.attack_name(tr, r)
        b = self._size(nk.Button(name, "b", "" if off else "primary"), NAME)
        nk.paint(b, "left", True).short = "" if r["name"] else tr("attack.unarmed_short")
        self._icon(b, ic.attack(self.session, r))
        b.setEnabled(r["available"] and not off)
        lack = style_pick.lack(self.session, r["group"], r["weapon"], tr) if r["unqualified"] else ""
        reason = tr("card.missing", items=", ".join(r.get("missing") or ()) or "?") if not r["available"] else ""
        b.setToolTip("\n".join(x for x in (tr("ns.second_hand_again", n=r["again"]) if r.get("again") else tr("ns.second_hand") if off else name, lack, reason) if x))
        line.addWidget(b)
        out, unfolded = {"button": b}, bool(mine) and self.unfolded(r)
        if mine:
            d = out["drop"] = self._size(nk.Button("", "b", look=lk.OPEN), DROP)
            d.sign = lk.UP if unfolded else lk.DOWN
            d.setToolTip(tr("ns.techniques_tip", n=len(mine)))
            d.clicked.connect(lambda _=False: self.fold(r))
            line.addWidget(d)
        hit = out["hit"] = self._size(nk.Number(al.signed(shown["to_hit"])), HIT if mine else HIT_ALONE)
        nk.paint(hit, "tone", "bad" if shown["to_hit"] < r["to_hit"] else "")
        line.addWidget(hit)
        out["damage"] = self._damage(shown, "attack", rid, "", r.get("again", 1) if off else None)
        line.addWidget(out["damage"])
        b.mark, words = ("", "") if off else ncr.mode_words(self, self.chosen, shown)
        words = nk.DOT.join(x for x in (words, cr.kind_words(self.session)) if x)
        crit = out["crit"] = np.Facts(nt.crit_words(shown), tr("card.feet", n=r["range_ft"]) if r.get("range_ft") else "", words)
        if not off and nt.touches(self.session, r):
            crit.parts.insert(1, (tr("class.touch"), False))
        line.addWidget(crit, 1)
        hc.attach(hit, nc.hit(tr, shown), sides=hc.UNDER)
        hc.attach(crit, nc.crit(tr, shown), sides=hc.UNDER)
        if not off:
            b.clicked.connect(lambda _=False: self.strike(rid))
            b.asked.connect(lambda: nt.weapon_card(self, r, b))
            hit.press = lambda: nt.number_card(self, "hit", shown, None, hit)
            quick_drag.source(self.win, b, lambda _pos: quick_drag.cells(self.win, "attack", rid))
        out["damage"].asked.connect(lambda: nt.number_card(self, "damage", shown, None, out["damage"]))
        extras = {} if off else self.read_mark(rid, crit)
        extras.update(self._extras(r, off, rid))
        for i, (key, w) in enumerate(extras.items()):
            if i == MOST_EXTRAS:
                line = QHBoxLayout()
                line.setSpacing(nk.px(self.scaled, "between_x"))
                line.addStretch(1)
                self.lay.addLayout(line)
            out[key] = self._size(w, READ if key.startswith("read:") else EXTRA)
            line.addWidget(w)
        self.widgets[(r["kind"], r["id"])] = out
        if not off and st.is_row(self.moment, "attack", rid, ""):
            self.lit_row = True
        if unfolded:
            out["fold"] = nt.inline(self, r, mine)
            self.lay.addWidget(out["fold"])

    def overload_card(self, at):
        """The card of the overload from the left column."""
        n = int(self.session.character.overload)
        word = self._tr("class.overload")
        return ncr.count_card(self, cr.Cell("overload", cr.COUNT, word, word, n, step=("adjust_value", {"resource": cr.OVERLOAD})), at)

    # ------------------------------------------------------------ the techniques under their weapon
    def unfolded(self, r):
        return (r["weapon"] or r["id"]) in (hm.get(self.session, UNFOLDED, ()) or ())

    def fold(self, r):
        """Kept for each weapon of the hero; the block shows itself at once."""
        got = hm.turned(self.win, UNFOLDED, r["weapon"] or r["id"], not self.unfolded(r))
        self.show_rows(self._tr, self.session)
        self.changed()
        return got

    def _icon(self, button, code):
        toks, side = ui_icons.tokens(self.win, self.session)
        if button.property("kind") == cp.PRIMARY:          # package 97: the picture has the colour of the word beside it
            toks = dict(toks, text=toks["accent_text"])
        button.setIcon(ui_icons.icon(code, toks, side))
        button.setIconSize(ui_icons.size(side))

    def damage_words(self, row, kind, oid, record, m=None):
        """"1d6+1d8+2" with everything that is switched on; of the last attack what its press will throw."""
        tr, session = self._tr, self.session
        if st.is_row(self.moment, kind, oid, record):
            return st.button_text(tr, session, self.moment), True
        said = st.row_formula(tr, session, row, m["id"] if m is not None else "")
        with mf.using(session.character):
            return said or rt.damage_formula(tr, row), False

    def _damage(self, row, kind, oid, record, only=None, m=None):
        said, lit = self.damage_words(row, kind, oid, record, m) if only is None else (rt.damage_formula(self._tr, row), False)
        w = self._size(nk.Button(said, "b", "primary" if lit else ""), COL)
        cp.grey(w, m is None or m["damage_mode"] != "none", "no_damage")
        hc.attach(w, nt.hurt(self, row, m), sides=hc.UNDER)
        w.clicked.connect(lambda _=False: rc.row_damage(self.win, self.run, kind, oid, record, only=only))
        return w

    def strike(self, rid):
        """The press of a weapon: the chosen technique with it; then "Attack" is chosen again, the switches stay."""
        key, was = self.chosen, self.chosen
        self.chosen, self.with_what = PLAIN, rid
        if key == PLAIN:
            got = rc.press_attack(self.win, self.run, rid)
        else:
            got = rc.copy_attack(self.win, self.run, rid, key[len(WAY):])
        if got is not None and hasattr(got, "ok") and not got.ok:
            self.chosen = was
        self.show_rows(self._tr, self.session)
        return got
