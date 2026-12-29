"""The ways of an item of a radial menu (package 83 F), without Qt: the cells of the outer ring. An attack: its special
attacks (own and of the style), then the aimed and the aggressive attack. A maneuver (own or one of the ten): the armed
things it can be made with. Any other item has none. of() -> (Way, ...); do = what a press of the cell does."""
from typing import NamedTuple, Tuple

from wp.app import icons as ic
from wp.app import quick_cells as qc
from wp.app import quick_more as qm
from wp.app import special_rows as sr
from wp.app import spell_reach as reach
from wp.app import spell_throws as spt
from wp.app import standard_rows as sdr
from wp.app import strikes as st
from wp.i18n import numbers as num
from wp.model import press
from wp.model import standard as std
from wp.rules_data import rules as rd
from wp.settings.radial_menus import outer_off, outer_scroll

SPECIAL, AIMED, AGGRESSIVE, MANEUVER, STANDARD = "special", std.AIMED, std.AGGRESSIVE, "maneuver", "standard"
CAST, HURT = "cast", "hurt"             # package 87A2 C3: the throws of a spell
TO, LIST = WHOM = "to", "to_list"        # package 96.2: whom a spell is cast on
PLACE, PLACES = 36.0, 5                 # degrees of a place, how many there are
NL = "\n"


class Way(NamedTuple):
    name: str
    price: str                         # short, for the cell
    number: str
    do: Tuple                          # (kind, ids...)
    text: str = ""                     # everything, for the plate beside the wheel
    why: str = ""                      # why it cannot be pressed; "" = it can
    mark: str = ""                     # the picture of the weapon
    picture: str = ""                  # the player's own picture first

    @property
    def dim(self):
        return bool(self.why)


def armed(session):
    """The attack records one is armed with, in the order of the doll, one a thing."""
    ch = session.character
    if ch is None:
        return ()
    with rd.using(ch):
        return std.armed(ch)


def armed_attacks(session):
    """The attack rows of what one is armed with: the main hand, the other one, the shield, natural attacks, the fist."""
    order = [r.item for r in armed(session)]
    rows = [r for r in qm.attacks(session) if r["weapon"] in order]
    return tuple(sorted(rows, key=lambda r: order.index(r["weapon"])))


def short_price(tr, row):
    """"2 act., 6 bal." of a special attack."""
    out = [tr("radial.price.actions", n=row["actions"])] if row["actions"] != 1 or not row["prices"] else []
    for kind, need, name, _have in row["prices"]:
        if kind == "balance" and row["balance_all"]:
            out.append(tr("radial.price.balance_all"))
        elif kind == "pool":
            out.append(tr("radial.price.pool_all", name=name) if row["pool_all"] else "%d %s" % (need, name))
        else:
            out.append(tr("radial.price." + kind, n=need))
    return ", ".join(out)


def hit_words(m, i):
    """"+5" of a technique with its weapon number i: the attack or the combat maneuver; "" = it rolls nothing."""
    if m["roll"] == "none":
        return ""
    _name, _hit, _damage, check = m["weapons"][i]
    return num.signed(check if m["roll"] == "cmb" else m["rows"][i]["to_hit"]) or "+0"


def _attack(session, tr, cell):
    r = next((r for r in qm.attacks(session) if r["id"] == cell["id"]), None)
    if r is None:
        return ()
    ch, rid, out = session.character, r["id"], []
    for m in marked_first(session, qm.maneuvers(session)):
        if not m["weapon"] or rid not in m["records"] or sr.need_of(m, rid):     # below its level: the list has it
            continue
        hit = hit_words(m, m["records"].index(rid))
        why = sr.why_with(tr, m, rid).replace(NL, "; ")
        out.append(Way(m["name"], short_price(tr, m), hit, (SPECIAL, m["id"], rid),
                       NL.join(qm.maneuver_lines(tr, m)), why))
    why = "" if r["available"] else tr("attack.missing", items=", ".join(r["missing"]) or "?")
    with rd.using(ch):
        n, actions = std.aimed(ch), press.attack(ch)
    price = tr("radial.price.actions", n=actions)
    out.append(Way(tr("way.aimed"), price, num.signed(r["to_hit"] - n), (AIMED, rid),
                   tr("radial.aimed_text", n=n, hit=num.signed(r["to_hit"] - n)), why))
    out.append(Way(tr("way.aggressive"), price, num.signed(r["to_hit"]), (AGGRESSIVE, rid),
                   tr("radial.aggressive_text", text=tr("way.aggressive.text")), why))
    return tuple(out)


def _weapon(session, tr, rid, number, do, lines):
    """The cell of one armed thing: its picture and the number."""
    r = next((r for r in qm.attacks(session) if r["id"] == rid), None)
    if r is None:
        return None
    st = qc.state(session, tr, session.setting("language"), {"kind": qc.ATTACK, "id": rid, "name": ""})
    name = qm.attack_name(tr, r)
    check = [tr("radial.check", n=number)] if number else []
    return Way(name, "", number, do, NL.join(check + lines), "", ic.attack(session, r), st.picture)


def _maneuver(session, tr, cell):
    m = next((m for m in qm.maneuvers(session) if m["id"] == cell["id"]), None)
    if m is None:
        return ()
    lines = [x for x in (sr.price_text(tr, m), sr.save_text(tr, m), m["text"], m["text_hit"]) if x]
    order = [r.rid for r in armed(session)]
    out = []
    for rid in sorted((x for x in m["records"] if x in order), key=order.index):
        _n, hit, _damage, cmb = m["weapons"][m["records"].index(rid)]
        number = num.signed(cmb if m["roll"] == "cmb" else hit) if m["roll"] != "none" else ""
        got = _weapon(session, tr, rid, number, (MANEUVER, m["id"], rid), lines)
        if got is not None:
            out.append(got._replace(why=sr.why_with(tr, m, rid).replace(NL, "; ")))
    return tuple(out)


def _standard(session, tr, cell):
    row = sdr.row(session, tr, cell["id"])
    if row is None:
        return ()
    out = []
    lines = [tr("radial.price.actions", n=row["actions"]), row["text"]]
    for rid, _name, number in row["with"]:
        out.append(_weapon(session, tr, rid, num.signed(number), (STANDARD, row["id"], rid), lines))
    return tuple(x for x in out if x is not None)


def _spell(session, tr, cell):
    """A spell that throws: with a roll to hit the cast with its roll, then its damage or healing as a throw of its own
    (package 91: every spell with dice, at most MOST parts; the others are in the list). The rest have no ways."""
    sp = next((x for x in session.character.spells if x.spid == cell["id"]), None)
    groups = spt.groups(session.character, sp) if sp is not None else ()
    whom = reach.others(session, sp)
    if sp is None or not sp.hit and not groups and not whom:
        return ()
    why = qc.state(session, tr, session.setting("language"), cell).why
    out = list(_whom(session, tr, sp, why)) if whom else []      # its dice stand after them
    first = len(out)
    if sp.hit:
        row = st.spell_now(tr, session, sp.spid).hits[0].row
        bonus = num.signed(row["to_hit"])
        out.append(Way(tr("radial.spell_hit"), bonus, bonus, (CAST, sp.spid),
                       "%s, %s" % (tr("radial.spell_hit_text", n=bonus), tr("throw.hit." + row["hit"])), why))
    for i, group in enumerate(groups[:spt.MOST - len(out) + first]):
        moment, word = st.spell_now(tr, session, sp.spid, i), spt.word(tr, group)
        text, case = st.button_text(tr, session, moment), spt.case_words(tr, group)
        plate = st.named(tr, moment, text) + (" (%s)" % case if case else "")
        out.append(Way(word, text, spt.capital(case) if i and case else word,
                       (HURT, sp.spid) + ((i,) if i else ()), plate))
    return tuple(out)


def _whom(session, tr, sp, why):
    """The outer places of a spell that can go to others: "To another" straight over it, the first creature left, the second right and so
    on; more than four: the last place opens the list. A spell for many: "All of mine" and "Choose"."""
    beasts = reach.creatures(session)
    if beasts and reach.many(sp):
        n = len(beasts) + 1
        everyone = (TO, sp.spid, reach.HERO) + tuple(b[0] for b in beasts)
        return (Way(tr("cast.all_mine", n=n), "", "", everyone, ", ".join([tr("cast.you")] + [b[1] for b in beasts]), why),
                Way(tr("cast.choose"), "", "", (LIST, sp.spid), "", why))
    most = PLACES - 1
    some = [Way(name, num.of(int(have), int(top)) if top else "", "", (TO, sp.spid, cid), "", why) for cid, name, have, top in beasts]
    if len(some) > most:
        some = some[:most - 1] + [Way(tr("cast.more"), "", "", (LIST, sp.spid), "", why)]
    left, right = some[0::2], some[1::2]
    return tuple(reversed(left)) + (Way(tr("cast.other"), "", "", (TO, sp.spid, reach.OTHER), tr("cast.other_tip"), why),) + tuple(right)


def widths(ways):
    """Degrees of the places of `_whom`: the part for all is two places wide."""
    return tuple(2 * PLACE if len(w.do) > 3 else PLACE for w in ways)


def middle(ways):
    """Which of them stands straight over the spell."""
    return next((i for i, w in enumerate(ways) if w.do[0] == TO and (len(w.do) > 3 or w.do[2] == reach.OTHER)), 0)


def marked_first(session, rows):
    """The marked maneuvers in the player's order, then the others (package 84: the places of the outer circle)."""
    favorites = session.character.favorites
    marked = [f[len(qm.FAVORITE):] for f in favorites if f.startswith(qm.FAVORITE)]
    order = {mid: n for n, mid in enumerate(marked)}
    return sorted(rows, key=lambda r: (0, order[r["id"]]) if r["id"] in order
                  else (0, len(order)) if qm.is_favorite(session, r["id"]) else (1, 0))


def key_of(way):
    """What "take out of the circle" remembers: the technique, aimed, aggressive, or a maneuver with a weapon."""
    kind, *ids = way.do
    if kind == SPECIAL:
        return "%s:%s" % (kind, ids[0])
    if kind in WHOM:                                   # never taken out one by one: they come and go with the creatures
        return "whom"
    if kind in (CAST, HURT):
        return ":".join([kind] + [str(x) for x in ids])
    if kind in (MANEUVER, STANDARD):
        return "%s:%s:%s" % (kind, ids[0], ids[1])
    return kind


def fitted(ways, places):
    """The one page of the outer circle when it does not turn: aimed and aggressive keep their places, the techniques
    fill the free ones."""
    fixed = [w for w in ways if w.do[0] in (AIMED, AGGRESSIVE)]
    others = [w for w in ways if w.do[0] not in (AIMED, AGGRESSIVE)]
    return tuple(others[:max(0, places - len(fixed))] + fixed)[:places]


_WAYS = {qc.ATTACK: _attack, qc.MANEUVER: _maneuver, qc.STANDARD: _standard, qc.SPELL: _spell}


def taken_out(session):
    """((key, name), ...) of the cells the player took out of the outer circles."""
    return outer_off(session.profile("classic"))


def scrolls(session):
    """Do the pages of the outer circle turn with the wheel of the mouse (off unless the player switched it on)?"""
    return outer_scroll(session.profile("classic"))


def attack_price(session, tr):
    """"1 act.": what the ordinary attack costs now (the inner sector of an attack)."""
    ch = session.character
    with rd.using(ch):
        return tr("radial.price.actions", n=press.attack(ch))


def of(session, tr, cell):
    """The ways of the item of a wheel; () = it has none."""
    if session.character is None or cell.get("kind") not in _WAYS:
        return ()
    gone = {key for key, _name in taken_out(session)}
    return tuple(w for w in _WAYS[cell["kind"]](session, tr, cell) if key_of(w) not in gone)
