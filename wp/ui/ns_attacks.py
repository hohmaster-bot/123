"""The attacks of the new main screen (package 94 B.7): what changes an attack (row 1: stance, enemy, terrain, extra damage), the common
techniques (row 2: one at a time, back to "Attack" after a strike), then one row for each weapon: the button that throws the hit
and the damage, the hit, the button of the damage alone, the crit; the arrow opens the techniques of this weapon (ns_techniques.py).
The tabs "Techniques" and "Abilities" are filled by ns_abilities.py. Nothing is counted here: the rows are those of
wp/app/attack_rows.py and wp/app/main_rows.py, the presses those of roll_copy.py."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout, QWidget

from wp.app import attack_rows as ar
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
from wp.ui import ns_kit as nk
from wp.ui import ns_techniques as nt
from wp.ui import quick_drag
from wp.ui import roll_copy as rc
from wp.ui import run_action as act
from wp.ui import spell_damage_ui as spd
from wp.ui import stance_pick
from wp.ui import weapon_ask
from wp.ui.blocks import Block

ATTACKS, MANEUVERS, ABILITIES = TABS = ("attacks", "maneuvers", "abilities")
PLAIN = "attack"                       # the common technique "Attack"
WAYS = (pd.AIMED, pd.AGGRESSIVE)
WAY, MECH = "way:", "mech:"
LEAST_ROWS = 2
COL, NAME, HIT, DROP, EXTRA = "col", "name", "hit", "drop", "extra"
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


class AttacksBlock(Block):
    def __init__(self, combat):
        QFrame.__init__(self, combat)
        self.pid, self.combat, self.strip, self.win = "attacks", combat, False, None
        self.setObjectName("block")
        self.box = QVBoxLayout(self)
        self.refreshed, self.stale = 0, True
        self.tab, self.chosen, self.hidden_view = ATTACKS, PLAIN, False
        self.session = self._tr = self.moment = None
        self.rows, self.scaled, self.sized = (), 1.0, []
        self.head = QHBoxLayout()
        self.head.setContentsMargins(0, 0, 0, 0)
        self.tabs = {}
        for t in TABS:
            b = self.tabs[t] = cp.kind(nk.Button("", "b"), "segment")
            b.setCheckable(True)
            b.setSizePolicy(b.sizePolicy().Policy.Fixed, b.sizePolicy().Policy.Fixed)
            b.clicked.connect(lambda _=False, x=t: self.show_tab(x))
            self.head.addWidget(b)
        self.head.addStretch(1)
        self.series_buttons = []
        self.series = QHBoxLayout()
        self.head.addLayout(self.series)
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
        self.series.setSpacing(max(1, round(4 * scale)))
        for b, w in zip(self.tabs.values(), nk.px(scale, "tab")):
            b.setFixedWidth(w)
        self._series_width()
        for g in self.findChildren(nk.Grid):
            g.set_scale(scale)
        self._widths()
        self.stale = True

    def _series_width(self):
        """44 px each; a narrow block gives them what the tabs leave."""
        n, gap = len(self.series_buttons), self.head.spacing()
        if not n:
            return
        left = self.width() - 2 * nk.px(self.scaled, "pad_x") - sum(b.width() + gap for b in self.tabs.values()) - (n - 1) * gap - 2
        most = nk.px(self.scaled, "series_w")
        for b in self.series_buttons:
            b.setFixedWidth(max(1, min(most, left // n)) if self.width() > most * n else most)

    def set_gap(self, _gap):
        self.set_scale(self.scaled)

    def set_fold(self, fold, one_row):
        pass

    def _widths(self):
        self._series_width()
        gap = nk.px(self.scaled, "between_x")
        col = max(1, (self.inner_widget.width() - 3 * gap) // 4)
        drop, small = nk.px(self.scaled, "drop"), max(1, round(4 * self.scaled))
        size = {COL: col, NAME: max(1, col - drop - small), DROP: drop, HIT: nk.px(self.scaled, "hit"), EXTRA: 2 * nk.px(self.scaled, "series_w") + small}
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
        nk.clear(self.series)
        self.series_buttons = []
        if not self.rows:
            return
        values, now = ar.series(self.session)
        for i, value in enumerate(values):
            b = cp.kind(nk.Button(mr.signed(value), "small"), "segment")
            b.setSizePolicy(b.sizePolicy().Policy.Fixed, b.sizePolicy().Policy.Fixed)
            b.setCheckable(True)
            b.setChecked(i == now)
            b.setToolTip(self.tr("attack.series_tip"))
            b.clicked.connect(lambda _=False, n=i: self.run("set_iterative_count", n=n))
            self.series.addWidget(b)
            self.series_buttons.append(b)

    # ------------------------------------------------------------ row 1: what changes an attack
    def mech_button(self, m, grid):
        """One switch, one button of an ability or of the extra damage; the row of the actions uses it too."""
        many = m.kind in (mr.STANCE, mr.FAMILY) and not nt.only(m)
        b = cp.kind(nk.Button(m.name + (" " + nk.DOWN if many else ""), "b"), "segment")
        b.setCheckable(True)
        b.setChecked(m.on)
        b.setEnabled(not m.why or m.on)
        b.setToolTip("\n".join(x for x in (m.tip, m.why if m.why not in m.tip else "") if x))
        b.clicked.connect(lambda _=False: self.press_mech(m, b))
        b.asked.connect(lambda: nt.mech_card(self, m, b))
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

    # ------------------------------------------------------------ row 2: the common techniques
    def common(self):
        """The techniques without a weapon group that work with every weapon of the list: ((key, name, icon row, why), ...)."""
        tr = self._tr
        out = [(PLAIN, tr("ns.attack"), None)] + [(WAY + w, tr("way.%s.short" % w), None) for w in WAYS]
        mine = {r["id"] for r in self.rows if r["kind"] == "attack"}
        return out + [(m["id"], m["name"], m) for m in self.rows if self.is_common(m, mine)]

    @staticmethod
    def is_common(m, mine):
        return m["kind"] == "maneuver" and m["weapon"] and not m["of_group"] and bool(m["rows"]) and mine <= set(m["records"])

    def _attacks(self):
        tr, attacks = self._tr, [r for r in self.rows if r["kind"] in ("attack", "off")]
        g = self.grid()
        mechs, common = mr.attack_row(self.session, tr), self.common() if attacks else []
        away = [m for m in mechs if self.hidden(MECH + m.key)]
        gone = [c for c in common if self.hidden(c[0])]
        lost = [r for r in attacks if r["kind"] == "attack" and self.hidden(*self.key_of(r))]
        if self.hidden_view:
            for m in away:
                self.back_button(g, MECH + m.key, m.name)
            for key, name, _r in gone:
                self.back_button(g, key, name)
            for r in lost:
                self.back_button(g, self.key_of(r)[0], qm.attack_name(tr, r), self.key_of(r)[1])
            self.back_cell(g)
            return
        for m in mechs:
            if m not in away:
                self.mech_button(m, g)
        g.next_row()
        if self.chosen not in [c[0] for c in common if c not in gone]:
            self.chosen = PLAIN
        for key, name, row in common:
            if (key, name, row) in gone:
                continue
            why = nt.sr.reason_text(tr, row) if row is not None and not row["available"] else ""
            b = self.techniques[key] = cp.kind(nk.Button(name, "b"), "segment")
            b.setCheckable(True)
            b.setChecked(key == self.chosen)
            b.setEnabled(not why)
            b.setToolTip(why or nt.does(self, key, row))
            b.clicked.connect(lambda _=False, k=key: self.pick(k))
            if key != PLAIN:
                b.asked.connect(lambda k=key, x=row, n=name, at=b: nt.common_card(self, k, n, x, at))
            g.put(b)
        if away or gone or lost:
            self.hidden_cell(g, len(away) + len(gone) + len(lost))
        self.area_least = nk.high(g.rows() + min(LEAST_ROWS, len(attacks) - len(lost)))      # the weapons are never pushed out of sight
        for i, r in enumerate(self.rows):
            if r["kind"] == "attack" and r not in lost:
                off = next((x for x in self.rows[i + 1:i + 2] if x["kind"] == "off"), None)
                self._weapon(r)
                if off is not None:
                    self._weapon(off, r["id"])
        if self.moment is not None and not self.lit_row:
            self._other_moment()

    def hidden_cell(self, g, n):
        """"Hidden . 2 >" in the last cell of the row."""
        b = self.techniques["hidden"] = nk.Button(self.tr("ns.hidden", n=n) + " " + nk.PLAY, "dash")
        b.clicked.connect(lambda _=False: self.show_hidden(True))
        g.put(b, place=nk.PX["grid"] - 1)
        return b

    def back_button(self, g, key, name, iid=""):
        b = self.techniques["back:" + key] = nk.Button(name + " \u21a9", "b")
        b.setToolTip(self.tr("ns.bring_back"))
        b.clicked.connect(lambda _=False: self.hide_it(key, iid, False))
        g.put(b)

    def back_cell(self, g):
        b = self.techniques["shown"] = cp.kind(nk.Button("\u25c2 " + self.tr("card.back"), "b"), "segment")
        b.setCheckable(True)
        b.setChecked(True)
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
        """(the row with the numbers of the chosen technique, the technique or None)."""
        if self.chosen == WAY + pd.AIMED:
            return st.rows_of(self._tr, self.session, r["id"], way=pd.AIMED)[0], None
        m = next((x for x in self.rows if x["kind"] == "maneuver" and x["id"] == self.chosen), None)
        return (m["rows"][m["records"].index(r["id"])], m) if m is not None and r["id"] in m["records"] else (r, None)

    def _weapon(self, r, first=""):
        tr, off = self._tr, r["kind"] == "off"
        rid = first or r["id"]
        shown, m = (r, None) if off else self.shown_row(r)
        line = QHBoxLayout()
        line.setContentsMargins(0, 0, 0, 0)
        line.setSpacing(nk.px(self.scaled, "between_x"))
        self.lay.addLayout(line)
        mine = [] if off else self.own_techniques(rid)
        name = qm.attack_name(tr, r)
        b = self._size(nk.Button(name, "b", "" if off else "primary"), NAME if mine else COL)
        nk.paint(b, "left", True).short = "" if r["name"] else tr("attack.unarmed_short")
        self._icon(b, ic.attack(self.session, r))
        b.setEnabled(r["available"] and not off)
        lack = style_pick.lack(self.session, r["group"], r["weapon"], tr) if r["unqualified"] else ""
        reason = tr("card.missing", items=", ".join(r.get("missing") or ()) or "?") if not r["available"] else ""
        b.setToolTip("\n".join(x for x in (tr("ns.second_hand") if off else name, lack, reason) if x))
        line.addWidget(b)
        out = {"button": b}
        if mine:
            line.setSpacing(0)
            line.addSpacing(max(1, round(4 * self.scaled)))
            d = out["drop"] = self._size(nk.Button(nk.DOWN, "b"), DROP)
            d.setToolTip(tr("ns.techniques_tip", n=len(mine)))
            d.clicked.connect(lambda _=False: nt.open_list(self, r, b))
            line.addWidget(d)
            line.addSpacing(nk.px(self.scaled, "between_x"))
        hit = out["hit"] = self._size(nk.Number(al.signed(shown["to_hit"])), HIT)
        line.addWidget(hit)
        line.addSpacing(nk.px(self.scaled, "between_x")) if mine else None
        kind, oid = ("maneuver", m["id"]) if m is not None else ("attack", rid)
        out["damage"] = self._damage(shown, kind, oid, rid if m is not None else "", 1 if off else None, m)
        line.addWidget(out["damage"])
        line.addSpacing(nk.px(self.scaled, "between_x")) if mine else None
        crit = out["crit"] = nk.Elided(nt.crit_words(shown), "word")
        line.addWidget(crit, 1)
        hc.attach(hit, nc.hit(tr, shown), sides=hc.UNDER)
        hc.attach(crit, nc.crit(tr, shown), sides=hc.UNDER)
        if not off:
            b.clicked.connect(lambda _=False: self.strike(rid))
            b.asked.connect(lambda: nt.weapon_card(self, r, b))
            hit.press = lambda: nt.number_card(self, "hit", shown, m, hit)
            quick_drag.source(self.win, b, lambda _pos: quick_drag.cells(self.win, "attack", rid))
        out["damage"].asked.connect(lambda: nt.number_card(self, "damage", shown, m, out["damage"]))
        extras = self._extras(r, off, rid)
        for i, (key, w) in enumerate(extras.items()):
            if i == MOST_EXTRAS:
                line = QHBoxLayout()
                line.setSpacing(nk.px(self.scaled, "between_x"))
                line.addStretch(1)
                self.lay.addLayout(line)
            elif mine and i < MOST_EXTRAS:
                line.addSpacing(nk.px(self.scaled, "between_x"))
            out[key] = self._size(w, EXTRA)
            line.addWidget(w)
        self.widgets[(r["kind"], r["id"])] = out
        if not off and st.is_row(self.moment, kind, oid, rid if m is not None else ""):
            self.lit_row = True

    def _icon(self, button, code):
        toks, side = ui_icons.tokens(self.win, self.session)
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
        w.setEnabled(m is None or m["damage_mode"] != "none")
        hc.attach(w, nt.hurt(self, row, m), sides=hc.UNDER)
        w.clicked.connect(lambda _=False: rc.row_damage(self.win, self.run, kind, oid, record, only=only))
        return w

    def strike(self, rid):
        """The press of a weapon: the chosen technique with it; then "Attack" is chosen again, the switches stay."""
        key, was = self.chosen, self.chosen
        self.chosen = PLAIN
        if key == PLAIN:
            got = rc.press_attack(self.win, self.run, rid)
        elif key.startswith(WAY):
            got = rc.copy_attack(self.win, self.run, rid, key[len(WAY):])
        else:
            got = rc.copy_maneuver(self.win, key, record=rid)
        if got is not None and hasattr(got, "ok") and not got.ok:
            self.chosen = was
        self.show_rows(self._tr, self.session)
        return got

    def _extras(self, r, off, rid):
        """Small buttons in the row of their weapon, only when there is something to press."""
        tr, out = self._tr, {}
        small = lambda w: nk.paint(w, "ns", "small")
        if r["reload"] and self.session.character.in_combat:
            out["reload"] = small(weapon_ask.reload_button(tr, self.run, r))
        if r["twf"] is not None and not off:
            b = out["twf"] = cp.kind(nk.Button(tr("ns.both"), "small"), "segment")
            b.setCheckable(True)
            b.setChecked(r["twf"])
            b.setToolTip("\n".join(x for x in (al.pair_words(tr, r), tr("attack.twf_tip")) if x))
            b.clicked.connect(lambda on: self.run("set_twf", rid=rid, on=bool(on)))
        if self.moment is not None and not off and self.moment.record in (rid, "") and self.moment.kind in ("attack", "maneuver") \
                and (self.moment.kind == "maneuver" or self.moment.oid == rid):
            out.update(self._after())
        return out

    def _after(self):
        """The buttons under the last attack: what comes after a hit, and which of several strikes hit."""
        tr, session, moment, out = self._tr, self.session, self.moment, {}
        for a in st.after_buttons(session, moment):
            b = out["after:" + a["aid"]] = nk.Button(a["name"], "small")
            b.setEnabled(not a["done"])
            b.setToolTip(a["name"] + "\n" + tr("after.done" if a["done"] else "after.tip"))
            b.clicked.connect(lambda _=False, x=a: rc.after_press(self.win, self.run, moment, x))
        if len(moment.hits) > 1:
            missed = st.state(session, moment)["missed"]
            n = len(moment.hits)
            b = out["hits"] = nk.Button(tr("ns.hits", n=n - len(missed), of=n) + " " + nk.DOWN, "small")
            b.setToolTip(tr("strike.hits_tip"))
            b.clicked.connect(lambda _=False: nt.hits_card(self, moment, b))
        return out

    def _other_moment(self):
        """The last attack was no weapon of the list (a spell, an ability): its name and its damage in a row of its own."""
        tr, moment = self._tr, self.moment
        line = QHBoxLayout()
        line.setSpacing(nk.px(self.scaled, "between_x"))
        name = self._size(nk.Elided(moment.name, "title", Qt.ElideMiddle), COL)
        said = st.named(tr, moment, st.button_text(tr, self.session, moment))
        b = self._size(nk.Button(said, "b", "primary"), COL)
        hc.attach(b, nc.of_moment(tr, self.session, moment), sides=hc.UNDER)
        b.clicked.connect(lambda _=False: rc.throw_damage(self.win, self.run, moment))
        for w in (name, self._size(nk.label(""), HIT), b):
            line.addWidget(w)
        more = dict(spd.others(self.win, self.run, moment), **self._after())
        for w in more.values():
            line.addWidget(self._size(nk.paint(w, "ns", "small"), EXTRA))
        line.addStretch(1)
        self.lay.addLayout(line)
        self.widgets[("strip", "")] = dict({"title": name, "damage": b}, **more)
