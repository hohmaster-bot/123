"""The attack list of the combat tab (package 58, P6: GP27, GP62; UI_WISHES "Classic screen v2" the attack list).
Package 87A: the damage of a row is a button of its own; the last attack has its damage lit and the ticks under its row.

One row per attack record (wp/app/attack_rows.py): the weapon button "<name> +N" (a click = use_attack: the quick
weapon button of package 34 stays; the unarmed attack is "Bezoruzhnyj +N"), the damage ("uron 1d8+3"; extra dice of
the weapon shown, never rolled), the critical range / multiplier ("krit ot 19, x2") and the type (blizhnij /
dal'nij / metatel'nyj). One row per maneuver: its name, the numbers with each matching weapon (to-hit, damage, CMB)
and its price. The hover of a number = its small card (package 93 3.5, wp/app/number_cards.py): the parts that are not 0
and their SOURCES (D-SRC). The program rolls no dice (DESIGN.md 2). An attack that is not available (its weapon not in the hands) is shown greyed with the reason.
"""
from PySide6.QtWidgets import QLabel, QPushButton, QVBoxLayout, QWidget

from wp.app import attack_rows as ar
from wp.app import number_cards as nc
from wp.app import small_card as sc
from wp.app.roll_text import confirm_bonus
from wp.app import icons as ic
from wp.app import quick_more as qm
from wp.app import special_rows as sr
from wp.app import standard_rows as sdr
from wp.app import style_pick
from wp.app import strikes as st
from wp.i18n import numbers as num
from wp.ui import components as cp
from wp.ui import hover_card as hc
from wp.ui import icons as ui_icons
from wp.ui import roll_copy as rc
from wp.ui import quick_drag
from wp.ui import strike_strip as strip
from wp.ui import tab_logic as tl
from wp.ui import weapon_ask
from wp.ui.flow_layout import FlowLayout
from wp.ui.form_dialog import open_form
from wp.ui.special_dialog import from_attack

NL = "\n"
AT = "@"                                  # the key of a second place of a special attack: id@record
INDENT = 20                               # px before a special attack under its weapon (UI, not a rule)
CUT = 44                                  # letters of a price or a reason in a row (UI)
ARROWS = ("\u25be", "\u25b8")             # open, folded


def split_key(key):
    """(maneuver id, record id or "") of the key of a row of the list."""
    mid, _at, rid = key.partition(AT)
    return mid, rid


def signed(n):
    return num.signed(int(n))


def damage_text(tr, r):
    base = (r["dice"] + (signed(r["damage"]) if r["damage"] else "")) if r["dice"] else signed(r["damage"])
    return tr("attack.damage", text=base + types_text(tr, r["types"]) + parts_text(tr, r["parts"]) + "".join(", " + x for x in r.get("marks") or ()))


def type_name(tr, t):
    """The damage type as a word after a number: "1d6 ogon'", "1d8 rubyashchee"."""
    return tl.label(tr, "attack.part." + t, tr("damage_type." + t))


def types_text(tr, types):
    return " " + "/".join(type_name(tr, t) for t in types) if types else ""


def part_text(tr, part):
    """One more part of the damage (package 73): "1d6+1 ogon'"."""
    dice, flat, dtype, note, _source = part
    number = dice + (signed(flat) if flat else "") if dice else num.plain(flat)
    return " ".join(x for x in (number, type_name(tr, dtype) if dtype else "", note) if x)


def parts_text(tr, parts):
    return "".join(" + " + part_text(tr, p) for p in parts)


D20 = nc.D20


def crit_text(tr, r):
    """"crit 19-20 x2, confirmation +0" (package 87B: the player throws it himself)."""
    low = r["crit_range"]
    return tr("attack.crit", range="%d-%d" % (low, D20) if low < D20 else D20, mult=r["crit_mult"], bonus="%+d" % confirm_bonus(r))


def pair_words(tr, r):
    """The penalties of two weapons and their Strength in words (they stood in the hover of the hit before package 93)."""
    if not r.get("pair"):
        return ""
    light, a, b, full = r["pair"]
    return NL.join((tr("attack.pair.light" if light else "attack.pair.plain", name=light, a=signed(a) if a else "0", b=signed(b) if b else "0"),
                    tr("attack.pair.full" if full else "attack.pair.half")))


def cut(text, most=CUT):
    """A long text of a row: its beginning; the whole of it is in the hover (package 84)."""
    text = str(text)
    return text if len(text) <= most else text[:most - 1].rstrip() + "\u2026"


def attack_name(tr, r):
    name = r["name"] or tr("attack.unarmed")
    return tr("attack.way", name=name, way=r["way"]) if r.get("way") else name     # package 78: the way of use


def special_numbers(tr, r, i):
    """"+2, 1d8+2 x2, if it hit: +1d20-3" of a special attack with its i-th weapon."""
    e = r["rows"][i]
    out = [signed(e["to_hit"])]
    if r["damage_mode"] != "none" and r["roll"] == "none":
        out.append(damage_text(tr, e))
    if r["strikes"][i] > 1:
        out.append(tr("attack.strikes", n=r["strikes"][i]))
    if r["extra"]:
        out.append(tr("attack.extra_strike", hit=signed(e["to_hit"] + r["extra_hit"])))
    return ", ".join(out)


class AttackList(QWidget):
    def __init__(self, block):
        super().__init__()
        self.block = block
        self.box = QVBoxLayout(self)
        self.box.setContentsMargins(0, 0, 0, 0)
        self.side = QWidget()              # package 79b F: the number of the next attack; the block puts it beside
        self.series = QVBoxLayout(self.side)     # the list, outside its scroll: all of it is always seen
        self.series.setContentsMargins(0, 0, 0, 0)
        self.series.setSpacing(1)
        self.series_buttons = []
        self.rows, self.widgets = (), {}

    def _clear(self):
        cp.drop_focus(self)
        while self.box.count():
            item = self.box.takeAt(0)
            lay = item.layout()
            if lay is not None:
                while lay.count():
                    w = lay.takeAt(0).widget()
                    if w is not None:
                        w.hide()
                        w.setParent(None)
                        w.deleteLater()
            elif item.widget() is not None:
                item.widget().hide()
                item.widget().setParent(None)
                item.widget().deleteLater()

    def height_of(self, n, width):
        """The height of the first n rows at this width (package 80)."""
        lines = [self.box.itemAt(i).layout() for i in range(min(n, self.box.count()))]
        high = sum(x.heightForWidth(width) if x.hasHeightForWidth() else x.sizeHint().height() for x in lines if x)
        return high + max(0, self.box.spacing()) * max(0, len(lines) - 1)

    def show_rows(self, tr, session):
        self._clear()
        self.rows = ar.rows(session) if session is not None else ()
        self.widgets = {}
        self.moment = st.shown(tr, session) if session is not None else None      # package 87A: the last attack
        self.strip_at = None
        specials = [r for r in self.rows if r["kind"] == "maneuver" and r["weapon"] and r["rows"]]
        folded = tuple(session.setting("special_folded")) if session is not None else ()
        placed = set()                     # package 83 C3: shown under its weapon, not again below
        main = ""                          # the attack an off hand belongs to
        for n, r in enumerate(self.rows):
            if r["kind"] == "maneuver" and r["id"] in placed:
                continue
            line = self._line()
            self.first = r["id"] if r["kind"] == "attack" else getattr(self, "first", "")
            if r["kind"] in ("attack", "off"):
                ws = self._attack(tr, r, line)
            else:
                ws = self._maneuver(tr, r, line)
            self.widgets[(r["kind"], r["id"])] = ws
            mine = [m for m in specials if r["kind"] == "attack" and r["id"] in m["records"]]
            if mine:
                rid = r["id"]
                shut = rid in folded
                fold = cp.kind(QPushButton(tr("attack.specials", n=len(mine), arrow=ARROWS[shut])), "segment")
                fold.clicked.connect(lambda _=False, x=rid: self._fold(x))
                line.addWidget(fold)
                ws["fold"] = fold
            if r["kind"] in ("attack", "off"):             # under both hands of two weapons
                main = r["id"] if r["kind"] == "attack" else main
                if not any(x["kind"] == "off" for x in self.rows[n + 1:n + 2]):
                    self._strip(tr, "attack", main)
            elif r["roll"] == "cmb" and r["rows"]:
                self._strip(tr, "maneuver", r["id"])
            if mine:
                for m in mine:
                    key = ("maneuver", m["id"])
                    if m["id"] in placed:
                        key = ("maneuver", m["id"] + AT + rid)
                    placed.add(m["id"])
                    if not shut:
                        self.widgets[key] = self._special(tr, m, rid)
                        self._strip(tr, "maneuver", m["id"], rid)
            line.addStretch(1)
        if self.moment is not None and self.strip_at is None:      # its row is folded or not in the list any more
            self._strip(tr, self.moment.kind, self.moment.oid, self.moment.record, titled=True)
        self._standard(tr, session)
        self._show_series(tr, session)

    def _strip(self, tr, kind, oid, record="", titled=False):
        """The ticks under the row of the last attack."""
        if self.strip_at is None and st.is_row(self.moment, kind, oid, record):
            self.strip_at = (kind, oid)
            self.widgets[("strip", "")] = strip.fill(self._line(), tr, self.block.win, self.block.session, self.block.run,
                                                     self.moment, titled)

    def _damage(self, tr, r, kind, oid, record=""):
        """The damage of a row: a press throws only it; of the last attack it says at once what will be thrown."""
        lit = st.is_row(self.moment, kind, oid, record)
        session = self.block.session
        said = st.button_text(tr, session, self.moment) if lit else st.row_formula(tr, session, r, oid if kind == "maneuver" else "")
        text = tr("strike.damage", text=said) if said else damage_text(tr, r)
        win, run = self.block.win, self.block.run
        return strip.damage_button(win, run, text, lambda: rc.row_damage(win, run, kind, oid, record), lit)

    def _hurt(self, tr, r, mid=""):
        """The card of the damage of a row (package 93 3.5)."""
        return nc.damage(tr, self.block.session, r, mid, name=r["name"] or tr("attack.unarmed"))

    def _second(self, tr, r):
        """The damage of the second weapon alone (package 87B)."""
        win, run, rid = self.block.win, self.block.run, self.first
        b = strip.damage_button(win, run, damage_text(tr, r), lambda: rc.row_damage(win, run, "attack", rid, only=r.get("again", 1)))
        hc.attach(b, self._hurt(tr, r), sides=hc.UNDER)
        return b

    def _standard(self, tr, session):
        """Package 83 E4: the ten maneuvers everybody has, under a folded heading after the player's own."""
        found = sdr.rows(session, tr) if session is not None and self.rows else ()
        if not found:
            return
        shut = not session.setting("standard_open")
        line = self._line()
        head = cp.kind(QPushButton(tr("std.folded") + " " + ARROWS[shut]), "segment")
        head.clicked.connect(lambda _=False: self._open_standard(shut))
        line.addWidget(head)
        line.addStretch(1)
        self.widgets[("standard", "")] = {"fold": head}
        win = self.block.win
        for r in () if shut else found:
            line = self._line()
            mid = r["id"]
            press = lambda _=False, x=mid: rc.copy_standard(win, x)
            name = QPushButton(r["name"])
            name.setObjectName("small")
            name.clicked.connect(press)
            number = QLabel(signed(r["number"]) if r["number"] else "+0")
            tip = tr("std.tip", text=r["text"], n=r["actions"])
            copy = rc.button(win, press)
            entries = [("roll.copy", press)]
            entries += [("with:" + rid, lambda x=mid, y=rid: rc.copy_standard(win, x, y),
                         tr("std.with_weapon", name=n, number="%+d" % v)) for rid, n, v in r["with"]]
            rc.context(win, name, tuple(entries))
            quick_drag.source(win, name, lambda _pos, x=mid: quick_drag.cells(win, "standard", x))
            out = {"name": name, "numbers": number, "copy": copy}
            for w in out.values():
                w.setToolTip(tip)
                line.addWidget(w)
            for w in (name, number):
                hc.attach(w, nc.standard(tr, r), sides=hc.UNDER)
            line.addStretch(1)
            self.widgets[("standard", mid)] = out

    def _open_standard(self, on):
        self.block.win.set_setting("standard_open", bool(on))
        self.block.win.character_changed()

    def _line(self):
        line = FlowLayout()                # package 67: a long attack wraps, its button is never cut
        self.box.addLayout(line)           # before its widgets: they count in the height at once (package 76)
        return line

    def _fold(self, rid):
        folded = list(self.block.session.setting("special_folded"))
        folded = [x for x in folded if x != rid] if rid in folded else folded + [rid]
        self.block.win.set_setting("special_folded", folded)
        self.block.win.character_changed()

    def _special(self, tr, r, rid):
        """A special attack under the weapon of record rid: name (a press), numbers with that weapon, price, reason."""
        line = self._line()
        gap = QWidget()
        gap.setFixedWidth(INDENT)
        line.addWidget(gap)
        i = r["records"].index(rid)
        win, mid = self.block.win, r["id"]
        press = lambda: rc.copy_maneuver(win, mid, record=rid)
        entry = r["rows"][i]
        why = sr.why_with(tr, r, rid)                   # package 84: this weapon may be below its level
        name = QPushButton(r["name"])
        name.setObjectName("small")
        name.clicked.connect(lambda _=False: press())
        self._icon(name, ic.technique(self.block.session, r) or ic.attack(self.block.session, entry))
        name.setEnabled(not why)
        nums = QLabel(special_numbers(tr, r, i))
        cost = QLabel(cut(sr.price_text(tr, r)))     # package 84: short here, in full in the hover
        cost.setObjectName("muted")
        out = {"name": name, "copy": rc.button(win, press), "numbers": nums, "cost": cost}
        if r["damage_mode"] != "none" and r["roll"] != "none":
            out = {"name": name, "copy": out["copy"], "numbers": nums, "damage": self._damage(tr, entry, "maneuver", mid, rid),
                   "cost": cost}
        out["copy"].setEnabled(not why)                 # beside the name: never alone on the next line
        if why:                            # grey with the reason in words, not by colour alone
            out["reason"] = QLabel(cut(why.replace(NL, ", ")))
            out["reason"].setObjectName("muted")
        hit = self._numbers(tr, r, entry, why)
        hc.attach(name, hit._replace(notes=hit.notes + nc.note(NL.join(x for x in (sr.save_text(tr, r), r["text"], r["text_hit"]) if x))),
                  sides=hc.UNDER)
        hc.attach(nums, hit, sides=hc.UNDER)
        cost.setToolTip(sr.price_text(tr, r))
        if "damage" in out:
            hc.attach(out["damage"], self._hurt(tr, entry, mid), sides=hc.UNDER)
        if "reason" in out:
            out["reason"].setToolTip(why)
        rc.context(win, name, (("roll.copy", press),
                               ("roll.copy_cmb", lambda: rc.copy_maneuver(win, mid, cmb=True, record=rid))))
        quick_drag.source(win, name, lambda _pos: quick_drag.cells(win, "maneuver", mid))
        out["star"] = self._star(tr, mid)
        for w in out.values():
            line.addWidget(w)
        line.addStretch(1)
        return out

    def _numbers(self, tr, r, entry, why=""):
        """The hit (when it rolls one) and under it the damage of a technique with this weapon."""
        hurt = self._hurt(tr, entry, r["id"]) if r["damage_mode"] != "none" else None
        if r["roll"] == "none":
            return hurt or sc.Card()
        return nc.hit(tr, entry, why)._replace(more=(hurt,) if hurt else ())

    def _icon(self, button, code):
        toks, side = ui_icons.tokens(self.block.win, self.block.session)
        button.setIcon(ui_icons.icon(code, toks, side))
        button.setIconSize(ui_icons.size(side))

    def _star(self, tr, mid):
        on = qm.is_favorite(self.block.session, mid)      # package 79: the menu "Maneuvers" shows the marked ones
        star = cp.kind(QPushButton("\u2605" if on else "\u2606"), "segment")
        star.setCheckable(True)
        star.setChecked(on)
        star.setToolTip(tr("attack.favorite_tip"))
        star.clicked.connect(lambda state, x=mid: self.block.run("set_favorite", kind="maneuver", oid=x, on=bool(state)))
        return star

    def _show_series(self, tr, session):
        """A button a penalty of the rule, the present one lit; a press sets the series by hand (undo, journal)."""
        while self.series.count():
            w = self.series.takeAt(0).widget()
            if w is not None:
                w.hide()
                w.setParent(None)
                w.deleteLater()
        self.series_buttons = []
        if not self.rows or session is None or session.character is None:
            return
        values, now = ar.series(session)
        for i, value in enumerate(values):
            b = cp.kind(QPushButton(signed(value) if value else "+0"), "segment")
            b.setCheckable(True)
            b.setChecked(i == now)
            b.setToolTip(tr("attack.series_tip"))
            b.clicked.connect(lambda _=False, n=i: self.block.run("set_iterative_count", n=n))
            self.series.addWidget(b)
            b.show()                       # counted in the height at once, not after the event loop
            self.series_buttons.append(b)
        self.series.addStretch(1)

    def _attack(self, tr, r, line):
        b = QPushButton(tr("attack.button", name=attack_name(tr, r), hit=signed(r["to_hit"])))
        b.setObjectName("small")
        b.clicked.connect(lambda _=False, rid=r["id"]: rc.press_attack(self.block.win, self.block.run, rid))
        b.setEnabled(r["available"])
        hc.attach(b, nc.hit(tr, r), sides=hc.UNDER)
        self._icon(b, ic.attack(self.block.session, r))   # package 79b D: the picture of the weapon
        dmg = self._second(tr, r) if r["kind"] == "off" else self._damage(tr, r, "attack", r["id"])
        if r.get("pair") and r["kind"] == "attack":        # package 87B: one press = both damages, each alone too
            first = r["id"]
            rc.context(self.block.win, dmg, (("strike.only", lambda: rc.row_damage(
                self.block.win, self.block.run, "attack", first, only=0), tr("strike.only", name=attack_name(tr, r))),))
        hc.attach(dmg, self._hurt(tr, r), sides=hc.UNDER)
        crit = QLabel(crit_text(tr, r))
        hc.attach(crit, nc.crit(tr, r), sides=hc.UNDER)
        kind = QLabel(tl.label(tr, "attack.type." + r["type"], r["type"]))
        kind.setObjectName("muted")
        kind.setToolTip(nc.reach(tr, r))
        out = {"button": b, "damage": dmg, "crit": crit, "type": kind}
        why = style_pick.lack(self.block.session, r["group"], r["weapon"], tr) if r["unqualified"] else ""
        price = ", ".join(tr(key, n=n) for key, n in zip(("attack.cost_actions", "attack.cost_reactions"), r["cost"]) if n)
        if price:                          # package 93: it stood in the hover of the hit
            out["cost"] = QLabel(price)
            out["cost"].setObjectName("muted")
        if why:                            # package 87B B-1.7: what is missing for the -4 to go
            out["lack"] = QLabel(cut(why))
            out["lack"].setObjectName("muted")
            out["lack"].setToolTip(why)
        if r["reload"] and self.block.session.character.in_combat:     # package 87D N5
            out["reload"] = weapon_ask.reload_button(tr, self.block.run, r)
        if r["from"]:                      # a natural attack (package 76): who gives it; the editor mode: its numbers there
            out["from"] = QLabel(tr("attack.from", name=r["from"]))
            out["from"].setObjectName("muted")
            out["from"].setToolTip(tr("attack.from_tip"))
            if self.block.session.editor_mode:
                out["edit"] = cp.by_key(QPushButton(tr("attack.edit")), "change")
                out["edit"].setToolTip(tr("attack.edit_tip", name=r["from"]))
                out["edit"].clicked.connect(lambda _=False, form=r["form"], name=r["from"]: open_form(self.block.win, *form, title=name))
        if r["kind"] == "off":             # the second attack of the same press (one action, one attack tag)
            b.setEnabled(False)
            b.setText(tr("attack.off_hand", name=attack_name(tr, r), hit=signed(r["to_hit"])))
        if r["twf"] is not None:
            out["twf"] = cp.kind(QPushButton(tr("attack.twf")), "segment")
            out["twf"].setCheckable(True)
            out["twf"].setChecked(r["twf"])
            out["twf"].setToolTip(NL.join(x for x in (pair_words(tr, r), tr("attack.twf_tip")) if x))
            out["twf"].clicked.connect(lambda on, rid=r["id"]: self.block.run("set_twf", rid=rid, on=bool(on)))
        if r["kind"] == "attack":          # package 79b E: the copy sign and the right mouse button
            win, rid = self.block.win, r["id"]
            copy = rc.button(win, lambda: rc.copy_attack(win, self.block.run, rid))
            copy.setEnabled(r["available"])
            rc.context(win, b, (("roll.copy", lambda: rc.copy_attack(win, self.block.run, rid)),)
                       + rc.attack_ways(win, self.block.run, rid) + rc.thing_ways(win, self.block.run, r["weapon"]) + (("special.form.new", lambda: from_attack(win, rid)),))
            quick_drag.source(win, b, lambda _pos: quick_drag.cells(win, "attack", rid))
            out = dict([("button", b), ("copy", copy)] + [(k, w) for k, w in out.items() if k != "button"])
        for w in out.values():
            line.addWidget(w)
        return out

    def _maneuver(self, tr, r, line):
        name, face = QLabel(tr("attack.maneuver", name=r["name"])), QLabel()       # package 87B: its picture
        toks, side = ui_icons.tokens(self.block.win, self.block.session)
        face.setPixmap(ui_icons.pixmap(ic.of_maneuver(self.block.session, r), toks, side))
        parts = []
        for (n, h, d, c), entry, need in zip(r["weapons"], r["rows"], r["needs"]):
            what = n or tr("attack.unarmed")
            if need and r["available"]:          # one of two weapons is below its level
                parts.append("%s: %s" % (what, sr.level_text(tr, need)))
                continue
            if r["roll"] == "cmb":
                parts.append(tr("attack.maneuver_cmb", name=what, cmb=signed(c)))
            elif r["roll"] == "none":
                if r["damage_mode"] != "none":
                    parts.append("%s: %s" % (what, damage_text(tr, entry)))
            else:
                parts.append(tr("attack.maneuver_weapon", name=what, hit=signed(h), dmg=signed(d), cmb=signed(c)))
        nums = QLabel("; ".join(parts) or ("" if r["rows"] else tr("attack.maneuver_none")))
        cost = QLabel(cut(sr.price_text(tr, r)))
        cost.setObjectName("muted")
        why = sr.reason_text(tr, r)
        cards = [self._numbers(tr, r, entry, "" if r["available"] else why)
                 for entry, need in zip(r["rows"], r["needs"]) if not (need and r["available"])]
        flat = [c for card in cards for c in (card._replace(more=()),) + card.more]
        card = flat[0]._replace(more=tuple(flat[1:])) if flat else sc.Card(rows=nc.why_rows(why))
        words = nc.note(NL.join(x for x in (sr.save_text(tr, r), r["text"], r["text_hit"]) if x))
        win, mid = self.block.win, r["id"]
        copy = rc.button(win, lambda: rc.copy_maneuver(win, mid))
        copy.setEnabled(bool(r["rows"]))
        for w in (face, name, copy, nums, cost):
            if w is not copy:
                w.setEnabled(r["available"])
            line.addWidget(w)
        for w in (face, name):
            hc.attach(w, card._replace(more=card.more + ((sc.Card(notes=words),) if words else ())), sides=hc.UNDER)
        if flat:
            hc.attach(nums, card, sides=hc.UNDER)
        cost.setToolTip(sr.price_text(tr, r))
        if not r["available"]:
            reason = QLabel(cut(why.replace(NL, ", ")))
            reason.setObjectName("muted")
            reason.setToolTip(why)
            line.addWidget(reason)
        star = self._star(tr, r["id"])
        line.addWidget(star)
        for w in (name, nums):
            rc.context(win, w, (("roll.copy", lambda: rc.copy_maneuver(win, mid)),
                                ("roll.copy_cmb", lambda: rc.copy_maneuver(win, mid, cmb=True))))
            quick_drag.source(win, w, lambda _pos: quick_drag.cells(win, "maneuver", mid))
        return {"name": name, "numbers": nums, "cost": cost, "star": star, "copy": copy}
