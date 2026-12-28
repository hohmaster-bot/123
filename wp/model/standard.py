"""The attacks and maneuvers everybody has (package 83 E, RULES/combat.md "Standard attacks and maneuvers"): shipped as
data, not copied onto the sheet, nothing to buy or delete. "Aimed attack" and "aggressive attack" are ways of pressing
an attack of a weapon; ten maneuvers against CMD have their number without a weapon and with every armed thing."""
import io
import json
import os
from dataclasses import replace

from wp.core import bonuses as bo
from wp.core import weapons as wpn
from wp.model import attack_view as av
from wp.model import blocks as blk
from wp.model import counted
from wp.model import derived_view as dv
from wp.model import iterative as itv
from wp.model import records as rec
from wp.model import stats_view as stv
from wp.rules_data import rules as rd

PREFIX = "maneuver:"                    # the effect target of one maneuver
AIMED, AGGRESSIVE = WAYS = ("aimed", "aggressive")
DOUBLE, ONE = HANDS = ("double", "one")    # package 87B: with both weapons / with one, whatever the toggle says
PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "rules_data", "maneuvers.json")


def _load(path=PATH):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


_DATA = _load()
MANEUVERS, ENCHANTED = tuple((str(i), int(n)) for i, n in _DATA["maneuvers"]), tuple(_DATA["enchanted"])
MASTERWORK = "masterwork"              # the source of its +1: not an enchantment
IDS = tuple(i for i, _n in MANEUVERS)
ORDER = ("weapon", "shield", "natural", "unarmed")   # of what one is armed with


def actions(mid):
    return next((n for i, n in MANEUVERS if i == mid), None)


def aimed(ch):
    """N of the aimed attack: -N to hit, +N to the lucky attack; it grows with the level."""
    return int(rd.const("way.aimed.base", ch)) + int(ch.level) // int(rd.const("way.aimed.per_levels", ch))


def armed(ch):
    """The attack records of what one is armed with, as the doll sees it: weapons by hand, shields, natural attacks,
    the unarmed attack last."""
    from wp.model import items as itm
    from wp.model import natural
    items = {it.iid: it for it in ch.items}
    out = []
    for r in rec.visible(ch):
        ok, _why = rec.attack_available(ch, r)
        if not ok:
            continue
        it = items.get(r.item)
        if r.item == rec.UNARMED or it is not None and itm.unarmed(it):
            place = (ORDER.index("unarmed"), False)
        elif natural.is_ref(r.item):
            place = (ORDER.index("natural"), False)
        elif it is None:
            continue
        else:
            place = (ORDER.index("shield" if rec.is_shield(it) else "weapon"), it.hand != "right")
        out.append((place, len(out), r))
    seen, result = set(), []
    for _place, _n, r in sorted(out, key=lambda x: (x[0], x[1])):
        if r.item not in seen:          # one attack a thing: the first of its records
            seen.add(r.item)
            result.append(r)
    return tuple(result)


def _typed(ch, mid, record):
    """The typed bonuses of this maneuver: the general ones and, with a weapon, the ones limited to it; stacked once."""
    ids = av.scope_ids(record, next((i for i in ch.items if i.iid == record.item), None)) if record is not None else frozenset()
    targets = (bo.CMB, bo.MANEUVER, PREFIX + mid, bo.ROLLS)
    found = [b for b in dv.all_bonuses(ch) if b.target in targets and (b.weapon is None or b.weapon in ids)]
    if record is not None and mid in ENCHANTED:            # package 94B: the enchantment of the activated weapon, typed: it never adds up
        found += [b for b in av.enchant_bonuses(ch, next((i for i in ch.items if i.iid == record.item), None)) if b.target == bo.ATTACK and b.source != MASTERWORK]
    return av.typed_lines(blk.unblocked(ch, [replace(b, weapon=None, target=bo.CMB) for b in found], bo.CMB), bo.CMB, frozenset())


def number(ch, mid, record=None):
    """The roll of the maneuver mid: without a weapon the general CMB, with one + the mastery attack bonus of the group
    it is used with and -4 below the required level; then the penalty of the round."""
    return sum(ln.value for ln in lines(ch, mid, record))


def lines(ch, mid, record=None):
    """Where the number comes from (package 94 C9): the lines of an attack, as the card of a number shows them."""
    ch = counted.view(ch, record.group if record is not None else None)      # package 84
    plain = stv.cmb(ch)
    out = [av.Line(label, v) for label, v in plain.lines if label != "bonuses"] + _typed(ch, mid, record)
    if record is not None:
        it = next((x for x in ch.items if x.iid == record.item), None)
        out += [av.Line("bonuses", wpn.mastery_flat(rec.group_picks(ch, record.group))["attack"], (record.group,)),
                av.Line("qualification", av.qualification(ch, record, it))]
    return tuple(out + [av.Line("iterative", itv.penalty(ch, record))])
