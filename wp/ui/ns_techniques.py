"""The cards of the attacks block (package 94 B.7, B.10): the list of the techniques of one weapon (the arrow beside its name), the card
of a weapon, of a technique, of a switch, of the hit and the damage, "which strikes hit". Everything the right button did in the
former list stands in these cards."""
from PySide6.QtWidgets import QHBoxLayout, QWidget

from wp.app import icons as ic
from wp.app import main_rows as mr
from wp.app import number_cards as nmc
from wp.app import quick_more as qm
from wp.app import special_rows as sr
from wp.app import strikes as st
from wp.ui import hover_card as hc
from wp.ui import icons as ui_icons
from wp.ui import ns_card as nc
from wp.ui import ns_kit as nk
from wp.ui import quick_drag
from wp.ui import roll_copy as rc
from wp.ui.form_dialog import open_form
from wp.ui.special_dialog import from_attack

NL = "\n"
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


def options_card(block, m, at):
    """The members of a switch, one press each: "name .......... what it gives"."""
    tr, win = block.tr, block.win

    def fill(card):
        card.head(tr("main.switch." + m.key))
        for o in m.options:
            w = QWidget()
            w.setObjectName("card_inner")
            lay = QHBoxLayout(w)
            lay.setContentsMargins(0, 0, 0, 0)
            lay.setSpacing(nk.px(card.scale, "between_x"))
            b = card._button("option:" + o.key, o.name, lambda x=o: block.choose(m, x), "segment", enabled=not o.why or o.on, checked=o.on,
                             tip=NL.join(x for x in (o.words, o.why) if x))
            b.setSizePolicy(b.sizePolicy().Policy.Fixed, b.sizePolicy().Policy.Fixed)
            b.setFixedWidth(card.wide * 2 // 5)
            lay.addWidget(b)
            lay.addWidget(nk.Elided(o.why or o.words, "word"), 1)
            w.setFixedHeight(nk.px(card.scale, "card_row"))
            card._rows().addWidget(w)
    return nc.show(win, fill, at, "card_wide")


def mech_card(block, m, at):
    """The right button on a switch or a boost: what it does, put it away, to the quick cells."""
    from wp.ui.ns_attacks import MECH
    tr, win = block.tr, block.win
    entries = []
    if m.kind == mr.PRESS and quick_drag.cells(win, "ability", m.fid):
        entries.append(("quick", tr("quick.to_panel"), lambda: [quick_drag.put(win, c) for c in quick_drag.cells(win, "ability", m.fid)
                                                                if c["id"].endswith(m.aid)]))
    if block.session.character.in_combat or m.kind == mr.STRIKE:
        entries += addon_entries(block, m)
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
            card.button("shown", "\u25c2 " + tr("card.back"), lambda: state.update(hidden=False), keep=True)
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
            card.button("hidden", tr("ns.hidden", n=len(gone)) + " " + nk.PLAY, lambda: state.update(hidden=True), keep=True)
            nk.paint(card.buttons["hidden"], "ns", "dash")
    card = nc.show(win, fill, at, "techniques")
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
