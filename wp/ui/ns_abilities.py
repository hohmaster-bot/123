"""The tabs "Techniques" and "Abilities" of the attacks block (package 94 B.7). Techniques = the maneuvers everybody has (a feint, a
trip ...) and the player's own ones without a weapon: a press throws the number, the card has the throw with each weapon.
Abilities = what is pressed, in groups that fold (favourites, the class, the race and the template, the feats, the things), and
below what always acts. What stands in a row of the main mechanics or goes with a cast is not repeated here."""
from typing import Any, NamedTuple, Tuple

from PySide6.QtWidgets import QHBoxLayout, QWidget

from wp.app import favorite_names as fn
from wp.app import main_facts as mf
from wp.app import main_rows as mr
from wp.app import number_cards as nmc
from wp.app import quick_cells as qc
from wp.app import roll_read as rr
from wp.app import standard_rows as sdr
from wp.app import throw_rows as tw
from wp.ui import hover_card as hc
from wp.ui import ns_card as nc
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import ns_parts as np
from wp.ui import ns_techniques as nt
from wp.ui import quick_drag
from wp.ui import roll_copy as rc
from wp.ui import run_action as act

FAVORITES, ALWAYS = "favorites", "always"
KINDS = (("class", ("class:",)), ("race", ("race:", "template:")), ("feats", ("",)))
STD, ACTIVE, FEAT = "std:", "active:", "feat:"
NL = "\n"
BARE, COLUMNS = "", 3                  # "no weapon"; the columns of the maneuvers
SHUT = {ALWAYS}                        # folded from the beginning
MANA = "res:mana"


class One(NamedTuple):
    key: str
    name: str
    kind: str                          # "active" / "favorite" / "text"
    data: Any = None


def _kind(source):
    return next(k for k, starts in KINDS if any(source.startswith(s) for s in starts))


def groups(session, tr) -> Tuple:
    """((group, (One, ...)), ...); () = the hero has no ability of this kind: no tab."""
    ch = session.character
    if ch is None:
        return ()
    marked, out = mr.marked(session), {k: [] for k, _s in KINDS}
    always, seen = [], set()
    for f in ch.feats:
        if not mf.reached(ch, f) or f.is_stance or f.title in seen:
            continue
        actives = [a for a in getattr(f, "actives", ()) if not a.at_cast and not a.spend.startswith(MANA)]
        for a in actives:
            if (f.fid, a.aid) not in marked:
                out[_kind(f.source)].append(One("%s%s/%s" % (ACTIVE, f.fid, a.aid), a.name or f.title, "active", (f.fid, a.aid)))
        if not f.actives and f.source.partition(":")[0] in ("class", "race", "template") and f.magic is None:
            always.append(One(FEAT + f.fid, f.title or f.fid, "text", f.fid))
        seen.add(f.title)
    favs = [One("favorite:" + key, fn.name(session, tr, *key.partition(":")[::2]), "favorite", key) for key in ch.favorites]
    found = [(FAVORITES, tuple(favs))] + [(k, tuple(v)) for k, v in out.items()] + [(ALWAYS, tuple(always))]
    return tuple((k, v) for k, v in found if v)


# ------------------------------------------------------------------ the maneuvers everybody has
def maneuvers(block):
    """"With" = everything the hero is armed with and "No weapon": the number at the right is the one WITH THIS WEAPON (R7 b)."""
    tr, session = block.tr, block.session
    mine = {r["id"] for r in block.rows if r["kind"] == "attack"}
    own = [m for m in block.rows if m["kind"] == "maneuver" and (not m["weapon"] or block.is_common(m, mine))]
    std = sdr.rows(session, tr)
    gone = [("own", m) for m in own if block.hidden(m["id"])] + [("std", r) for r in std if block.hidden(STD + r["id"])]
    if block.hidden_view:
        g = block.grid()
        for kind, r in gone:
            block.back_button(g, r["id"] if kind == "own" else STD + r["id"], r["name"])
        return block.back_cell(g)
    arms = [(rid, name) for rid, name, _n in (std[0]["with"] if std else ())] + [(BARE, tr("ns.bare"))]
    if len(arms) > 1:
        block.lay.addWidget(_with(block, arms))
        block.lay.addWidget(nk.line())
    g = nk.Grid(COLUMNS)
    g.set_scale(block.scaled)
    block.lay.addWidget(g)
    for r in std:
        if ("std", r) not in gone:
            _standard(block, g, r)
    for m in own:
        if ("own", m) not in gone:
            _own(block, g, m)
    if gone:
        block.hidden_cell(block.grid(), len(gone))
    return None


def _with(block, arms):
    """The weapon used last on "Attacks" is chosen already; the player's own press here wins until the next strike."""
    tr, keys = block.tr, [k for k, _n in arms]
    if block.with_what not in keys:
        block.with_what = next((k for k in keys if k != BARE), BARE)
    w = QWidget()
    w.setObjectName("list_inner")
    lay = QHBoxLayout(w)
    lay.setContentsMargins(0, 0, 0, 0)
    lay.setSpacing(nk.px(block.scaled, "between_x"))
    word = nk.label(tr("ns.with"), "word")
    word.setFixedWidth(nk.px(block.scaled, "hit"))
    strip = block.strip_with = np.Strip(lambda k: (setattr(block, "with_what", k), block.show_rows(block._tr, block.session), block.changed()))
    strip.put(arms, block.with_what)
    strip.set_scale(block.scaled)
    lay.addWidget(word)
    lay.addWidget(strip, 1)
    return w


def _own(block, g, m):
    tr, win = block.tr, block.win
    rid = block.with_what if block.with_what in m["records"] else ""
    i = m["records"].index(rid) if rid else 0
    why = "" if m["available"] else nt.sr.reason_text(tr, m)
    number = m["rows"] and (m["weapons"][i][3] if m["roll"] == "cmb" else m["rows"][i]["to_hit"])
    b = nk.Button(m["name"], "b")
    b.tail, b.tail_strong = mr.signed(number) if m["rows"] and m["roll"] != "none" else "", True
    nk.paint(b, "left", True)
    b.setEnabled(not why and bool(m["rows"]))
    b.setToolTip(why or nt.does(block, m["id"], m))
    b.clicked.connect(lambda _=False: rc.copy_maneuver(win, m["id"], record=rid) if rid else rc.copy_maneuver(win, m["id"]))
    b.asked.connect(lambda: nt.common_card(block, m["id"], m["name"], m, b))
    g.put(b)
    block.techniques[m["id"]] = b


def _standard(block, g, r):
    tr, win, mid = block.tr, block.win, r["id"]
    record = block.with_what if any(x[0] == block.with_what for x in r["with"]) else ""
    number = next((n for rid, _name, n in r["with"] if rid == record), r["number"])
    b = nk.Button(r["name"], "b")
    b.tail, b.tail_strong = rr.tail(block.session, (qc.STANDARD, mid), mr.signed(number)), True
    nk.paint(b, "left", True)
    hc.attach(b, nmc.standard(tr, sdr.with_weapon(block.session, r, record)), sides=hc.UNDER)
    b.clicked.connect(lambda _=False: rc.copy_standard(win, mid, record) if record else rc.copy_standard(win, mid))

    def card():
        entries = [("throw", tr("card.throw"), lambda: rc.copy_standard(win, mid))]
        entries += [("with:" + rid, tr("std.with_weapon", name=n, number="%+d" % v), lambda x=rid: rc.copy_standard(win, mid, x))
                    for rid, n, v in r["with"]]
        cells = quick_drag.cells(win, "standard", mid)
        if cells:
            entries.append(("quick", tr("quick.to_panel"), lambda: quick_drag.put(win, cells[0])))
        entries.append(("hide", tr("card.hide"), lambda: block.hide_it(STD + mid, "", True)))
        return nc.actions(win, b, r["name"], entries, tr("std.tip", text=r["text"], n=r["actions"]))
    b.asked.connect(card)
    quick_drag.source(win, b, lambda _pos: quick_drag.cells(win, "standard", mid))
    g.put(b)
    block.techniques[STD + mid] = b


# ------------------------------------------------------------------ the abilities
def abilities(block):
    tr = block.tr
    shut = block.__dict__.setdefault("shut_groups", set(SHUT))
    gone = [o for _g, ones in block.ability_groups for o in ones if block.hidden(o.key)]
    if block.hidden_view:
        g = block.grid()
        for o in gone:
            block.back_button(g, o.key, o.name)
        return block.back_cell(g)
    for group, ones in block.ability_groups:
        ones = [o for o in ones if o not in gone]
        if not ones:
            continue
        head = nk.Button(tr("ns.group." + group), "plain", look=lk.OPEN)
        head.sign = lk.RIGHT if group in shut else lk.DOWN
        head.clicked.connect(lambda _=False, x=group: fold(block, x))
        block.lay.addWidget(head)
        block.techniques["group:" + group] = head
        if group in shut:
            continue
        g = block.grid()
        for o in ones:
            b = {"active": _active, "favorite": _favorite, "text": _text}[o.kind](block, o)
            g.put(b)
            block.techniques[o.key] = b
    if gone:
        block.hidden_cell(block.grid(), len(gone))
    return None


def fold(block, group):
    block.shut_groups ^= {group}
    block.show_rows(block._tr, block.session)
    block.changed()


def words_of(f, a=None):
    return NL.join(x for x in ((a.text if a is not None else "") or f.text,) if x)


def _active(block, o):
    from wp.ui.status_blocks import active_tip
    tr, win, session = block.tr, block.win, block.session
    f, a = tw.active(session, *o.data)
    h = qc.active_hover(session, f, a)
    b = nk.Button(tr("actives.with_dc", name=o.name, dc=h["save"][1]) if h.get("save") else o.name, "b", look=lk.LAMP if a.add_status else lk.ACT)
    on = bool(a.add_status and mf.running(session.character, a.add_status))
    b.setCheckable(bool(a.add_status))
    b.setChecked(on)
    b.setEnabled(not h.get("refused"))
    b.setToolTip(NL.join(x for x in (words_of(f, a), active_tip(tr, h)) if x))

    def press():
        r, text = act.use_active(win, block.run, f.fid, a.aid, h, o.name)
        if text:
            win.status(text)
        if r is None or not r.ok:
            b.setChecked(on)
    b.clicked.connect(lambda _=False: press())
    b.asked.connect(lambda: ability_card(block, o, f, a, b, press if not h.get("refused") else None))
    return b


def ability_card(block, o, f, a, at, press=None):
    from wp.ui.status_blocks import active_tip
    tr, win = block.tr, block.win
    on = "feat:" + f.fid in block.session.character.favorites
    entries = [("use", tr("card.use"), press)] if press is not None else []
    entries.append(("star", tr("ns.star_off" if on else "ns.star_on"), lambda: block.run("set_favorite", kind="feat", oid=f.fid, on=not on)))
    cells = [c for c in quick_drag.cells(win, "ability", f.fid) if a is None or c["id"].endswith(a.aid)]
    if cells:
        entries.append(("quick", tr("quick.to_panel"), lambda: quick_drag.put(win, cells[0])))
    entries.append(("hide", tr("card.hide"), lambda: block.hide_it(o.key, "", True)))
    tip = active_tip(tr, qc.active_hover(block.session, f, a)) if a is not None else ""
    return nc.actions(win, at, o.name, entries, NL.join(x for x in (words_of(f, a), tip) if x))


def _text(block, o):
    f = next(x for x in block.session.character.feats if x.fid == o.data)
    b = nk.Button(o.name, "b", look=lk.OPEN)
    b.setToolTip(words_of(f))
    b.clicked.connect(lambda _=False: ability_card(block, o, f, None, b))
    b.asked.connect(lambda: ability_card(block, o, f, None, b))
    return b


def _favorite(block, o):
    """A press uses the favourite; the card takes the star away."""
    tr, win, session = block.tr, block.win, block.session
    kind, _sep, oid = o.data.partition(":")
    ch = session.character
    if kind == "feat":
        f = next((x for x in ch.feats if x.fid == oid), None)
        first = next(iter(getattr(f, "actives", ())), None)
        if first is not None:
            return _active(block, One(o.key, first.name or o.name, "active", (oid, first.aid)))
    b = nk.Button(o.name, "b")

    def card():
        return nc.actions(win, b, o.name, (("star", tr("ns.star_off"), lambda: block.run("set_favorite", kind=kind, oid=oid, on=False)),))

    def press():
        if kind == "attack":
            return rc.press_attack(win, block.run, oid)
        if kind == "maneuver":
            return rc.copy_maneuver(win, oid)
        if kind == "spell":
            return act.cast(win, session, win.tr, block.run, spid=oid)
        it = next((i for i in ch.items if i.iid == oid), None) if kind == "item" else None
        if it is not None and act.gl.usable(it):
            return act.use_item(block.run, it, win)
        return card()
    b.clicked.connect(lambda _=False: press())
    b.asked.connect(card)
    return b
