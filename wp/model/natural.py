"""The natural attacks a character has now (package 76 D, RULES/combat.md "Natural attacks"): of every carrier that acts, a
feat or an ability always, a status while it is on, an item while it is worn.

An attack is an attack record with a card made on the fly, so to hit, pain, the iterative penalty and the bonuses are counted
like for a weapon (attack_view.py); nothing is stored but the carrier. It needs no hands and nothing in them, it is no doll
slot, it is never a primary record. ref = the id of the record and of its card: natural:<kind>:<carrier id>:<attack id>."""
from typing import Any, NamedTuple

from wp.core.effects import is_effective
from wp.model import items as itm
from wp.model.attack_kind import MELEE
from wp.model.character import AttackRecord, Item
from wp.model.pool_view import CARRIERS

PREFIX = "natural:"
GROUP = "natural"                      # no weapon group: no mastery, no qualification; a bonus may aim at it


class Given(NamedTuple):
    ref: str
    coll: str                          # the collection of the carrier: feats / items / statuses
    cid: str                           # its id there
    carrier: Any
    attack: Any                        # a NaturalAttack


def is_ref(iid):
    return str(iid).startswith(PREFIX)


def _acts(kind, x):
    return itm.worn(x) if kind == "item" else kind != "status" or is_effective(x)


def _rows(ch):
    """Every attack of now (Given) in the order of the sheet."""
    for kind, (coll, key) in CARRIERS.items():
        for x in getattr(ch, coll):
            if getattr(x, "natural_attacks", ()) and _acts(kind, x):     # a weapon group gives none
                for a in x.natural_attacks:
                    yield Given("%s%s:%s:%s" % (PREFIX, kind, getattr(x, key), a.nid), coll, getattr(x, key), x, a)


def find(ch, ref):
    """The Given of a record id, or None."""
    return next((g for g in _rows(ch) if g.ref == ref), None)


def _record(g):
    """Package 77: the settings of the attack where a weapon attack has them (AttackRecord); melee without a factor = x1."""
    a = g.attack
    kind = a.attack_kind or MELEE
    mult = 1 if a.damage_mult is None and kind == MELEE else a.damage_mult
    return AttackRecord(rid=g.ref, item=g.ref, group=GROUP, stat=a.stat, kind=kind, damage_stat=a.damage_stat or None,
                        damage_mult=mult, iterative_step=a.iterative_step, cost_reactions=a.cost_reactions, cost_actions=a.cost_actions)


def records(ch):
    return tuple(_record(g) for g in _rows(ch))


def carrier_name(x):
    return getattr(x, "title", "") or getattr(x, "name", "")


def name(ch, ref):
    got = find(ch, ref)
    return ref if got is None else got.attack.name or carrier_name(got.carrier)


def card(ch, ref):
    """The weapon card of a natural attack, or None."""
    got = find(ch, ref)
    if got is None:
        return None
    a = got.attack
    return Item(iid=ref, name=name(ch, ref), damage_small=a.dice, damage_medium=a.dice, dmg_type=a.damage_type,
                crit_range=int(a.crit_range), crit_mult=int(a.crit_mult), keen=a.keen, finesse=a.finesse)


def extra(ch, ref):
    """((dice, type, carrier id),): the one more part of its damage."""
    got = find(ch, ref)
    return ((got.attack.extra, got.attack.extra_type, got.cid),) if got is not None and got.attack.extra else ()
