"""Package 58 (P6, GP27, GP62): the attack list of the combat tab, Qt-free (D25: wp/ui reads only wp/app). One row per
visible attack record (the weapons in the hands, natural attacks, the unarmed attack always: RULES/combat.md
"Attacks are shown only for weapons held in the hands ... plus the unarmed attack always") and one per maneuver of the
character (RULES/combat.md "Maneuvers"). Numbers only: the program rolls no dice (DESIGN.md 2).

attack(s): {"kind": "attack", "id": record id, "weapon": item iid or "unarmed", "name": the item name ("" = unarmed),
    "type": melee / ranged / thrown, "group", "available", "missing" (names), "to_hit", "damage", "dice" (the dice of
    the character's size, "" = none), "types" (of these dice), "parts" ((dice, flat, type, note, source name), ...), "crit_range", "crit_mult", "lucky",
    "from" (a natural attack, package 76: the name of its carrier, "" = a weapon), "form" (the form of its
    natural attacks and its id), "cost" (actions: shown only, reactions: spent by the attack),
    "iterative", "hit_lines" / "damage_lines": ((label, value, (source names ...)), ...)}.
maneuver(s): {"kind": "maneuver", "id", "name", "available", "reasons" (ids), "cost" (actions, balance, spirit),
    "weapons": ((weapon name, to_hit, damage, cmb), ...)}.
Every number comes from the views attacks / maneuvers (wp/model/attack_view.py, maneuver_view.py); the names of the
sources are the records that give them (D-SRC): an item, a status, a feat, a weapon group (its name), else the id.
"""
from dataclasses import replace

from wp.app import dice_shown as dsh
from wp.app import form_words
from wp.app import special_rows as sr
from wp.model import size_view
from wp.model import special as spc
from wp.model import attack_kind as akd
from wp.model import attack_view as av
from wp.model import counted
from wp.model import damage_parts as dp
from wp.model import iterative as itv
from wp.model import maneuver_view as mv
from wp.model import mastery as mst
from wp.model import natural
from wp.model import records as rec
from wp.model import sources as src
from wp.model import strike as stk
from wp.model import twf
from wp.model import weapon_props as wpr
from wp.model.cache import cached

UNARMED = rec.UNARMED
SMALL = "small"
LIGHT = "light"
KEY = "source."


def _name(ch, iid):
    if iid == UNARMED:
        return ""
    if natural.is_ref(iid):
        return natural.name(ch, iid)
    it = next((x for x in ch.items if x.iid == iid), None)
    return it.name if it is not None else iid


def _source(ch, s):
    """The name of the record of a bonus source: a sheet record by its name, else the i18n key "source.<id>" (the
    window translates it: "morale scale" -> source.morale_scale); an item by its name, a weapon group by its title."""
    name = src.source_name(ch, s)
    if not name.startswith(KEY):
        return name
    if any(it.name == s for it in ch.items):        # an item bonus names the item by its name
        return s
    if mst.node(ch, s) is not None:                 # a weapon group (proficiency): its title, else its id
        return mst.stored_title(ch, s) or s
    return KEY + s.replace(" ", "_")


def source_lines(ch, lines):
    return tuple((ln.label, int(ln.value), tuple(_source(ch, s) for s in ln.sources if s)) for ln in lines)


def _dice(ch, a, kind=""):
    """The damage dice for the size of the character."""
    small, medium, *_rest = tuple(a.dice) + ("", "")
    return size_view.die(ch, small or "", medium or "", kind) if small or medium else ""


def _usual(ch, a, kind=""):
    """The usual dice when the size of the hero changes them, else ""."""
    small, medium, *_rest = tuple(a.dice) + ("", "")
    return dsh.shown(ch, small, medium, kind)[1]


def _part(ch, p):
    return p.dice, p.flat, p.dtype, p.note, _source(ch, p.source)


def damage_marks(ch):
    """Package 87C: the words every attack of the character carries ("magic", "silver"): effects "damage_mark"."""
    from wp.model import sheet_targets as stg
    return tuple(dict.fromkeys(note for _src, _v, note in stg.entries(ch, "damage_mark") if note))


def card_parts(ch, item):
    """The extra damage written on the card of a weapon (the hover of the item)."""
    return tuple(_part(ch, p) for p in dp.of_card(ch, item))


def _way(ch, item, group):
    """The way of use, only for a weapon that has two or more (package 78): "" otherwise; rows() gives its name."""
    if item is None or len(mst.ways(ch, item)) <= 1:
        return ""
    return group


def target_of(row, maneuver="", free=False):
    """The attack of a row as a switch sees it."""
    return stk.Target(row["type"], row["group"], row.get("wkind", ""), maneuver, free, row.get("grip", ""), row.get("called", ""))


def surer(row, switches):
    """The row with what these switches add to the confirmation of a crit (queue task 65)."""
    more = tuple(("bonuses", stk.number(s, "confirm"), (s.name,)) for s in switches if stk.number(s, "confirm"))
    return dict(row, confirm_lines=tuple(row.get("confirm_lines") or ()) + more) if more else row


def _switched(ch, row, maneuver=""):
    """The row with what the switches of the damage that are on add to the attack (package 87B) and to its confirmation (task 65)."""
    row = surer(row, stk.chosen(ch, ch, target_of(row, maneuver)))
    more = stk.to_hit(ch, target_of(row, maneuver))
    return dict(row, to_hit=row["to_hit"] + sum(n for _name, n in more),
                hit_lines=row["hit_lines"] + tuple(("bonuses", n, (name,)) for name, n in more)) if more else row


def _grip(record, item):
    """How a switch that asks about the grip sees it (strike.held): both hands, a light weapon or the other hand, else one hand."""
    if record is None:
        return ""
    if record.grip == av.TWO and item is not None:
        return av.TWO
    return LIGHT if record.grip == av.OFF or item is not None and item.finesse else ""


def attack_row(ch, a, maneuver=""):
    return _switched(ch, _attack_row(ch, a), maneuver)


def _attack_row(ch, a):
    item = next((x for x in ch.items if x.iid == a.weapon), None)
    record = next((r for r in rec.records(ch) + rec.visible(ch) if r.rid == a.record), None)
    seen = wpr.card(ch, item, a.group)                   # package 93: a thing used with "Throwing" is thrown
    kind = akd.kind(record, seen) if record is not None else akd.MELEE
    giver = natural.find(ch, a.weapon)
    return {"kind": "attack", "id": a.record, "weapon": a.weapon, "name": _name(ch, a.weapon), "type": kind,
            "group": a.group, "wkind": item.wkind if item is not None else a.weapon, "unqualified": bool(av.qualification(ch, record, item)) if record is not None else False,
            "way": _way(ch, item, a.group), "available": bool(a.available), "missing": tuple(_name(ch, m) or m for m in a.missing),
            "grip": _grip(record, item), "called": item.name if item is not None else "",
            "confirm_lines": source_lines(ch, a.confirm_lines),
            "to_hit": int(a.to_hit), "damage": int(a.damage), "dice": _dice(ch, a, spc.die_kind(ch, record, seen)),
            "marks": damage_marks(ch), "types": tuple(a.types),           # package 73: the types of the own dice and the parts of every source
            "parts": tuple(_part(ch, p) for p in a.parts), "crit_range": int(a.crit_range), "crit_mult": int(a.crit_mult),
            "lucky": int(a.lucky), "iterative": int(a.iterative), "hit_lines": source_lines(ch, a.to_hit_lines),
            "size": size_view.size(ch), "usual": _usual(ch, a, spc.die_kind(ch, record, seen)),      # package 93: "3d6 (usually 1d12)"
            "damage_lines": source_lines(ch, a.damage_lines), "crit_hint": a.crit_hint,
            "from": natural.carrier_name(giver.carrier) if giver else "",
            "form": (giver.coll + "_natural", giver.cid) if giver else (),
            "twf": bool(record.twf) if record is not None and twf.offered(ch, record) else None,   # package 77: None = not offered
            "reload": wpr.reload_cost(ch, item), "empty": wpr.empty(ch, item),       # package 87D N5
            "range_ft": int(seen.range_ft) if seen is not None and kind != akd.MELEE else 0,
            "notes": wpr.said(ch, item, a.group), "notes_hit": wpr.said(ch, item, a.group, wpr.SAID_HIT),       # package 93
            "cost": (record.cost_actions, record.cost_reactions) if record is not None else (0, 0)}


def attack_rows(ch):
    """The attacks; two weapons at once (RULES/combat.md "Two-weapon fighting"): the main one with its penalty, then the off hand."""
    out = []
    for a in av.all_attacks(ch):
        row = attack_row(ch, a)
        if row["twf"] and a.available:
            pair = twf.combination(ch, a.record)
            said = {"pair": (pair.light_name, pair.main_penalty, pair.off_penalty, pair.full)}      # package 87B: why
            out += [dict(attack_row(ch, pair.main), **said), dict(attack_row(ch, pair.off), kind="off", grip=LIGHT, twf=None, **said)]
            out += [dict(attack_row(ch, x), kind="off", grip=LIGHT, twf=None, again=n, id="%s#%d" % (x.record, n), **said) for n, x in enumerate((pair.off,) + pair.more, 1) if n > 1]      # queue task 65
        else:
            out.append(row)
    return tuple(out)


def offs(rows, i):
    """The strikes of the other hand that belong to the attack at i: one, or more with the feats (queue task 65)."""
    out = []
    for r in rows[i + 1:]:
        if r["kind"] != "off":
            break
        out.append(r)
    return out


def _own_dice(m, a):
    """The own dice of a technique do not grow with the size (RULES/combat.md; queue task 40: they did)."""
    return {} if spc.of(m).damage_mode in (spc.WEAPON, spc.PLUS) else {"dice": a.dice[-1], "usual": ""}


def _whole(m):
    """What a technique does to its whole damage: the maximum, x2, half (package 87D N3)."""
    sp = spc.of(m)
    return {"maxed": sp.max_damage, "doubled": sp.damage_double, "halved": sp.damage_half}


def _cmb_lines(ch, a):
    """Package 95R: where the number of a combat maneuver with this weapon comes from (attack_view.record_cmb)."""
    from wp.model import stats_view as stv
    gained = int(a.cmb) - int(stv.cmb(ch).total)
    return source_lines(ch, tuple(av.Line(label, v) for label, v in stv.cmb(ch).lines if v) + ((av.Line("bonuses", gained, (a.group,)),) if gained else ()))


def maneuver_row(ch, m):
    facts = _maneuver_row(ch, m)
    if facts["roll"] == "cmb" or facts.get("maneuver"):
        views = [w.view for w in m.weapons if w.view is not None]
        facts["rows"] = tuple(dict(r, cmb_lines=_cmb_lines(ch, a)) for r, a in zip(facts["rows"], views))
    if counted.once(ch):                       # package 95R: only the first roll of the press has it
        then = counted.later(ch)
        other = _maneuver_row(then, mv.view_one(then, next(x for x in ch.maneuvers if x.mid == m.mid)))
        facts["rows"] = tuple(dict(r, later=_hits(x)) for r, x in zip(facts["rows"], other["rows"]))
        facts["seconds"] = tuple(r and dict(r, **_hits(x)) for r, x in zip(facts["seconds"], other["seconds"]))
    return facts


def _hits(row):
    return {"to_hit": row["to_hit"], "hit_lines": row["hit_lines"]}


def _maneuver_row(ch, m):
    record = next((x for x in ch.maneuvers if x.mid == m.mid), None)
    return {"kind": "maneuver", "id": m.mid, "name": m.name, "available": bool(m.available),
            **sr.facts(ch, record, m), "per_natural": spc.of(record).per_natural,
            "weapon_names": tuple(_name(ch, w.item) for w in m.weapons),
            "counts": record is not None and mv.counts_attack(record),     # package 80: copying it is an attack
            "reasons": tuple(m.reasons), "cost": tuple(m.cost),
            "weapons": tuple((_name(ch, w.item), int(w.to_hit), int(w.damage), int(w.cmb)) for w in m.weapons),
            "rows": tuple(dict(attack_row(ch, w.view, m.mid), **_whole(record), **_own_dice(record, w.view)) for w in m.weapons
                          if w.view is not None),    # the copied roll
            "seconds": tuple(dict(attack_row(ch, w.second, m.mid), grip=LIGHT, **_whole(record), **_own_dice(record, w.second)) if w.second is not None else None
                             for w in m.weapons if w.view is not None)}      # package 87B: of a paired technique


def series(session):
    """The numbers of the four buttons beside the attacks and which one the next attack takes: ((0, -5, ..), 1)."""
    ch = session.character
    from wp.rules_data import rules as rd
    with rd.using(ch):
        values = itv.choices(ch)
    return values, min(ch.iterative_count, len(values) - 1)


def free_row(session, rid, ch=None):
    """The row of one attack as a free attack makes it (package 79b F): no iterative penalty, one weapon."""
    ch = session.character if ch is None else ch
    from wp.rules_data import rules as rd
    attacks = tuple(replace(r, twf=False) if r.rid == rid else r for r in ch.attacks)
    with rd.using(ch):
        return next((r for r in attack_rows(replace(counted.free(ch), iterative_count=0, attacks=attacks))
                     if r["kind"] == "attack" and r["id"] == rid), None)


def rows(session, ch=None):
    """The attack rows then the maneuver rows of the open character (read with its rule constants, GOTCHAS); ch = another
    state of it (package 87A: the moment of an attack)."""
    ch = session.character if ch is None else ch
    if ch is None:
        return ()
    from wp.rules_data import rules as rd
    from wp.app import mastery_data
    with rd.using(ch):
        attacks, maneuvers = _raw(ch)
        said = lambda r: dict(r, way=mastery_data.way_name(session, r)) if r is not None and r.get("way") else r
        return tuple(dict(said(r)) for r in attacks) + tuple(
            dict(r, rows=[said(x) for x in r["rows"]], seconds=tuple(said(x) for x in r["seconds"])) for r in maneuvers)


@cached
def _raw(ch):
    """The rows of one moment, counted once (package 89B: the wheel asked for them ten times while it opened)."""
    return attack_rows(ch), tuple(maneuver_row(ch, m) for m in mv.maneuver_view(ch))


# ------------------------------------------------------------ own attack records (the window "Pools, attacks, maneuvers")
def weapons(session):
    """((item id, name), ...): the weapons and shields an attack record can be made with (package 77)."""
    return tuple((it.iid, it.name) for it in session.character.items if rec.attack_groups(it) and it.iid != UNARMED)


def new_record(session, iid):
    """The parameters of add_attack for a new record: the first group of the thing, two hands for a two-handed one."""
    it = next((x for x in session.character.items if x.iid == iid), None)
    if it is None:
        made = rec.default_unarmed()
        return {"iid": made.item, "group": made.group, "grip": made.grip}
    return {"iid": iid, "group": rec.attack_groups(it)[0], "grip": "two" if it.hands == rec.TWO_HANDED else "one"}


def record_text(session, r, unarmed):
    """An attack record in words: the thing and its weapon group."""
    group = rec.read(session.character, r).group
    return (_name(session.character, r.item) or unarmed) + " (" + form_words.group_name(session, group) + ")"
