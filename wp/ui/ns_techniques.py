"""The cards of the attacks block (package 94 B.7, B.10): the list of the techniques of one weapon (the arrow beside its name), the card
of a weapon, of a technique, of a switch, of the hit and the damage, "which strikes hit". Everything the right button did in the
former list stands in these cards."""
from PySide6.QtGui import QPainter
from PySide6.QtWidgets import QHBoxLayout, QWidget

from wp.app import own_things
from wp.app import icons as ic
from wp.app import main_facts as mf
from wp.app import main_rows as mr
from wp.app import number_cards as nmc
from wp.app import quick_more as qm
from wp.app import special_rows as sr
from wp.app import strikes as st
from wp.ui import hover_card as hc
from wp.ui import icons as ui_icons
from wp.ui import ns_card as nc
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import ns_own
from wp.ui import quick_drag
from wp.ui import roll_copy as rc
from wp.ui.form_dialog import open_form
from wp.ui.special_dialog import from_attack

NL = "\n"
FOLD_COLUMNS, FOLD_LEFT = 3, 16
RETURN = " \u21a9"


def crit_words(row):
    return nmc.crit_text(row)


def hurt(block, row, m=None):
    tr = block.tr
    return nmc.damage(tr, block.session, row, m["id"] if m is not None else "", name=row["name"] or tr("attack.unarmed"))


def does(block, key, m):
    """One line: what a technique does."""
    if m is None:
        from wp.ui.ns_attacks import WAY
        return block.tr("ns.does." + key[len(WAY):] if key.startswith(WAY) else "ns.does.attack", n=block_aimed(block))
    return NL.join(x for x in (sr.price_text(block.tr, m), sr.save_text(block.tr, m), m["text"], m["text_hit"]) if x)


def block_aimed(block):
    from wp.app import press_data as pd
    return pd.aimed_number(block.session.character)


# ------------------------------------------------------------------ one of several
def only(m):
    """The one thing of a switch that has nothing to choose from: a press on the switch is the choice."""
    one = [o for o in m.options if o.key]
    return one[0] if len(one) == 1 and (one[0].on or not one[0].why) else None


def options_card(block, m, at, *more):
    """The members of a switch, one press each: "name .......... what it gives"; more = entries under them."""
    tr, win = block.tr, block.win

    def fill(card):
        card.head(tr("main.switch." + m.key))
        made = []
        for o in m.options:
            b = card._button("option:" + o.key, o.name, lambda x=o: block.choose(m, x), enabled=not o.why or o.on, checked=o.on,
                             tip=NL.join(x for x in (o.words, o.why) if x))
            b.tail = o.gives
            made.append(b)
        card.choices(made)
        for key, text, do in more:
            card.button(key, text, do)
    return nc.show(win, fill, at)


def mech_card(block, m, at, *more):
    """The right button on a switch or a boost: what it does, put it away, to the quick cells."""
    from wp.ui.ns_attacks import MECH
    tr, win = block.tr, block.win
    entries = []
    if m.kind == mr.PRESS and quick_drag.cells(win, "ability", m.fid):
        entries.append(("quick", tr("quick.to_panel"), lambda: [quick_drag.put(win, c) for c in quick_drag.cells(win, "ability", m.fid)
                                                                if c["id"].endswith(m.aid)]))
    if block.session.character.in_combat or m.kind == mr.STRIKE:
        entries += addon_entries(block, m)
    entries += list(more)
    entries.append(("hide", tr("card.hide"), lambda: block.hide_it(MECH + m.key, "", True)))
    return nc.actions(win, at, m.name, entries, NL.join(x for x in (m.tip, m.why if m.why not in m.tip else "") if x))


def addon_entries(block, m):
    """"Also on free attacks": the tick the right click menu of a status of extra damage has."""
    from wp.app import status_list as sl
    from wp.ui.status_list import StatusBox
    if m.kind != mr.STRIKE or "statuses" not in block.win.blocks:
        return []
    it = next((x for x in sl.items(block.session) if x.key == m.sid), None)
    if it is None:
        return []
    box = StatusBox(block.win.blocks["statuses"], it)
    menu = box.menu()
    acts = {k: a for k, a in menu.acts.items() if k in ("free", "edit", "form", "attacks")}
    out = [("status:" + k, a.text(), a.trigger) for k, a in acts.items()]
    block.kept_menu = (box, menu)              # they live as long as the next one is opened
    return out


def common_card(block, key, name, m, at):
    tr, win = block.tr, block.win
    entries = [("hide", tr("card.hide"), lambda: block.hide_it(key, "", True))]
    if m is not None:
        entries = technique_entries(block, m, "") + entries
    return nc.actions(win, at, name, entries, does(block, key, m))


def technique_entries(block, m, rid):
    tr, win, mid = block.tr, block.win, m["id"]
    on = qm.is_favorite(block.session, mid)
    out = [("copy", tr("roll.copy"), lambda: rc.copy_maneuver(win, mid, record=rid)),
           ("cmb", tr("roll.copy_cmb"), lambda: rc.copy_maneuver(win, mid, cmb=True, record=rid)),
           ("star", tr("ns.star_off" if on else "ns.star_on"), lambda: block.run("set_favorite", kind="maneuver", oid=mid, on=not on))]
    cells = quick_drag.cells(win, "maneuver", mid)
    if cells:
        out.append(("quick", tr("quick.to_panel"), lambda: quick_drag.put(win, cells[0])))
    if own_things.is_sheet_attack(block.session, mid):         # package 99: made for this hero only
        out.append(("to_mine", tr("own.to_mine"), lambda: ns_own.to_mine(win, "technique", mid)))
    return out


# ------------------------------------------------------------------ a weapon
def weapon_card(block, r, at):
    """Everything the right button did with an attack, and its techniques on the other tab."""
    tr, win, rid = block.tr, block.win, r["id"]
    run = block.run
    entries = [("copy", tr("roll.copy"), lambda: rc.copy_attack(win, run, rid))]
    entries += [(key, tr(key), do) for key, do in rc.attack_ways(win, run, rid)]
    if r.get("pair"):
        entries.append(("only", tr("strike.only", name=qm.attack_name(tr, r)), lambda: rc.row_damage(win, run, "attack", rid, only=0)))
    entries += [(key, text, do) for key, do, text in rc.thing_ways(win, run, r["weapon"])]
    entries.append(("new", tr("special.form.new"), lambda: from_attack(win, rid)))
    cells = quick_drag.cells(win, "attack", rid)
    if cells:
        entries.append(("quick", tr("quick.to_panel"), lambda: quick_drag.put(win, cells[0])))
    if r["from"] and block.session.editor_mode:
        entries.append(("edit", tr("attack.edit"), lambda: open_form(win, *r["form"], title=r["from"])))
    entries.append(("hide", tr("card.hide"), lambda: block.hide_it(*block.key_of(r), True)))
    price = ", ".join(tr(key, n=n) for key, n in zip(("attack.cost_actions", "attack.cost_reactions"), r["cost"]) if n)
    words = NL.join(x for x in (tr("attack.type." + r["type"]), nmc.reach(tr, r), price, tr("attack.from", name=r["from"]) if r["from"] else "") if x)
    return nc.actions(win, at, qm.attack_name(tr, r), entries, words)


def open_list(block, r, at):
    """The techniques of this weapon over the block: a button = the throw, the hit, the damage, the price; one that is not possible now
    says why; the hidden ones behind the last row."""
    win, rid, state = block.win, r["id"], {"hidden": False}
    iid = r["weapon"] if any(i.iid == r["weapon"] for i in block.session.character.items) else ""

    def fill(card):
        tr = block.tr
        now = next((x for x in block.rows if x["kind"] == "attack" and x["id"] == rid), r)
        card.head(tr("ns.techniques_of", name=qm.attack_name(tr, now)), tr("ns.hit_and_damage"))
        mine = block.own_techniques(rid)
        gone = [m for m in mine if block.hidden(m["id"], iid)]
        if state["hidden"]:
            for m in gone:
                card.button("back:" + m["id"], m["name"] + RETURN, lambda x=m: block.hide_it(x["id"], iid, False), keep=True, tip=tr("ns.bring_back"))
            if not gone:
                state["hidden"] = False
            card.button("shown", tr("card.back"), lambda: state.update(hidden=False), keep=True)
            if gone:
                return
        style = [m for m in mine if m not in gone and m["stances"]]
        others = [m for m in mine if m not in gone and not m["stances"]]
        for i, part in enumerate((style, others)):
            if i and part and style:
                card._rows().addWidget(nk.line())
            for m in part:
                row(block, card, m, rid, iid, at)
        if gone:
            card.button("hidden", tr("ns.hidden", n=len(gone)), lambda: state.update(hidden=True), keep=True).dress(lk.OPEN, lk.RIGHT)
    card = nc.show(win, fill, at)
    card.rid = rid
    return card


def row(block, card, m, rid, iid, at):
    tr, win, scale = block.tr, block.win, card.scale
    i = m["records"].index(rid)
    entry, why = m["rows"][i], sr.why_with(tr, m, rid)
    w = QWidget()
    w.setObjectName("card_inner")
    lay = QHBoxLayout(w)
    lay.setContentsMargins(0, 0, 0, nk.px(scale, "between_y"))
    lay.setSpacing(nk.px(scale, "between_x"))
    name = card._button("throw:" + m["id"], m["name"], lambda: rc.copy_maneuver(win, m["id"], record=rid), "primary", enabled=not why)
    fixed = name.sizePolicy().Policy.Fixed
    name.setSizePolicy(fixed, fixed)
    name.setFixedWidth(nk.px(scale, "technique_button"))
    nk.paint(name, "left", True)
    toks, side = ui_icons.tokens(win, block.session)
    code = ic.technique(block.session, m)
    if code:
        name.setIcon(ui_icons.icon(code, toks, side))
        name.setIconSize(ui_icons.size(side))
    lay.addWidget(name)
    throws = m["roll"] != "none"
    hit = nk.Number(nmc.sc.signed(m["weapons"][i][3] if m["roll"] == "cmb" else entry["to_hit"]) if throws else "")
    hit.setFixedWidth(nk.px(scale, "hit"))
    lay.addWidget(hit)
    said, lit = block.damage_words(entry, "maneuver", m["id"], rid, m) if m["damage_mode"] != "none" else ("", False)
    times = m["strikes"][i]
    dmg = card._button("damage:" + m["id"], said + (" \u00d7%d" % times if said and times > 1 else ""),
                       lambda: rc.row_damage(win, block.run, "maneuver", m["id"], rid), "primary" if lit else "", enabled=bool(said) and not why)
    dmg.setSizePolicy(fixed, fixed)
    dmg.setFixedWidth(nk.px(scale, "technique_damage"))
    lay.addWidget(dmg)
    price = nk.Elided((why.replace(NL, ", ") if why else sr.price_text(tr, m)), "word")
    lay.addWidget(price, 1)
    hurts = hurt(block, entry, m) if said else None
    numbers = nmc.hit(tr, entry, why)._replace(more=(hurts,) if hurts else ()) if throws else hurts or nmc.sc.Card(rows=nmc.why_rows(why))
    words = NL.join(x for x in (sr.save_text(tr, m), m["text"], m["text_hit"]) if x)
    hc.attach(name, numbers._replace(notes=numbers.notes + nmc.note(words)), sides=hc.UNDER)
    if hurts:
        hc.attach(dmg, hurts, sides=hc.UNDER)
    entries = technique_entries(block, m, rid) + [("hide", tr("card.hide"), lambda: block.hide_it(m["id"], iid, True))]
    name.asked.connect(lambda: nc.actions(win, at, m["name"], entries, does(block, m["id"], m)))
    card._rows().addWidget(w)
    card.rows.append((m["name"], why or price.full))


class Folded(nk.Grid):
    """The techniques under their weapon: three columns, 16 px in, a line at the left from the first to the last row."""

    def paintEvent(self, event):
        super().paintEvent(event)
        p = QPainter(self)
        p.fillRect(lk.size(6), 0, lk.size(2), self.height(), lk.ink("control_outline"))
        p.end()


def price_short(tr, m):
    """"1 a . 2": the actions and what it costs; the whole price stands in the hover."""
    costs = [tr("special.price.balance_all") if kind == "balance" and m["balance_all"] else str(need) for kind, need, _name, _have in m["prices"]]
    return tr("ns.price", a=m["actions"], b="+".join(costs)) if costs else tr("ns.price_free", a=m["actions"])


def touches(session, r):
    """This attack goes against the touch AC now (the first natural attack of a round with the mark of the transmuter)."""
    return mf.first_touch(session.character, r["id"])


def inline(block, r, mine):
    tr, win, rid = block.tr, block.win, r["id"]
    iid = r["weapon"] if any(i.iid == r["weapon"] for i in block.session.character.items) else ""
    shown = [m for m in mine if not block.hidden(m["id"], iid)]
    most = FOLD_COLUMNS * block.rows_left
    cut = len(shown) > most or len(shown) < len(mine)
    g = Folded(FOLD_COLUMNS)
    g.set_scale(block.scaled)
    g.lay.setContentsMargins(lk.size(FOLD_LEFT), 0, 0, 0)
    rows = shown[:most - 1] if cut and len(shown) >= most else shown
    for m in rows:
        i = m["records"].index(rid)
        entry, why = m["rows"][i], sr.why_with(tr, m, rid)
        b = block.techniques["%s@%s" % (m["id"], rid)] = nk.Button(m["name"].partition(" (")[0], "b")       # the weapon stands above it already
        b.tail = price_short(tr, m)
        b.setEnabled(not why)
        b.clicked.connect(lambda _=False, x=m: rc.copy_maneuver(win, x["id"], record=rid))
        throws = m["roll"] != "none"
        hurts = hurt(block, entry, m) if m["damage_mode"] != "none" else None
        card = nmc.hit(tr, entry, why)._replace(more=(hurts,) if hurts else ()) if throws else hurts or nmc.sc.Card(rows=nmc.why_rows(why))
        words = NL.join(x for x in (m["name"] if b.cut() else "", sr.price_text(tr, m), sr.save_text(tr, m), m["text"], m["text_hit"]) if x)
        hc.attach(b, card._replace(notes=card.notes + nmc.note(words)), sides=hc.UNDER)
        entries = technique_entries(block, m, rid) + [("damage", tr("card.damage"), lambda x=m: rc.row_damage(win, block.run, "maneuver", x["id"], rid))] * bool(hurts)
        entries.append(("hide", tr("card.hide"), lambda x=m: block.hide_it(x["id"], iid, True)))
        b.asked.connect(lambda x=m, at=b, e=entries: nc.actions(win, at, x["name"], e, does(block, x["id"], x)))
        g.put(b)
        block.techniques.setdefault(m["id"], b)
    if cut:
        n = len(mine) - len(rows)
        b = block.techniques["more@" + rid] = nk.Button(tr("ns.more_n", n=n), "b", look=lk.OPEN)
        b.sign = lk.RIGHT
        b.clicked.connect(lambda _=False: open_list(block, r, b))
        g.put(b)
    block.rows_left = max(1, block.rows_left - g.rows())
    return g


# ------------------------------------------------------------------ the numbers of an attack
def number_card(block, what, r, m, at):
    """"Hit" / "Damage": every source that is not 0; in the editor mode the same card is changed (B.10)."""
    tr, win = block.tr, block.win
    got = nmc.hit(tr, r) if what == "hit" else hurt(block, r, m)

    def fill(card):
        card.head(got.head[0], got.head[-1])
        for line in got.rows:
            card.row(line.cells[0], line.cells[-1] if len(line.cells) > 1 else "")
        for text in got.notes:
            card.note(text)
        if win.session.editor_mode:
            from wp.ui import ns_number
            card.rule()
            number = "%s:%s" % (what, r["weapon"] or r["group"])

            def edit():
                one = ns_number.open_card(win, number, at)
                if one is not None:
                    one.about.go(ns_number.EDIT)
                    one.reload()
            card.button("change", tr("card.change"), edit)
    return nc.show(win, fill, at)


def hits_card(block, moment, at):
    """Which of several strikes hit: a tick each."""
    win, session, tr = block.win, block.session, block.tr

    def turn(n):
        missed = set(st.state(session, moment)["missed"])
        st.tick(session, moment, missed=tuple(sorted(missed ^ {n})))
        block.show_rows(block._tr, session)

    def fill(card):
        missed = st.state(session, moment)["missed"]
        card.head(tr("strike.hits"))
        card.line(*[("hit:%d" % n, str(n + 1), lambda n=n: turn(n), {"keep": True, "checked": n not in missed}) for n in range(len(moment.hits))])
    return nc.show(win, fill, at)
