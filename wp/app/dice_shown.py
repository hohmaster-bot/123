"""The dice of a weapon as THIS character throws them (package 93 3.2; RULES/combat.md "The size in the dice"): one function for
every place that shows the dice of a thing: the catalog, the shops, the creation, the inventory, the attacks. Qt-free.

shown(ch, small, medium) -> (the dice of the hero, the usual ones or "" when they are the same); without a hero: the medium ones.
text(tr, ch, thing) -> "3d6 (usually 1d12)"; a double weapon: both ends. thing: a catalog entry (a mapping) or an Item."""
from wp.model import derived_view  # noqa: F401 - it reads body_view first (they know each other)
from wp.model import body_view  # noqa: E402
from wp.model import special as spc


def shown(ch, small, medium):
    small, medium = str(small or ""), str(medium or "")
    usual = medium or small
    if ch is None or not usual:
        return usual, ""
    die, steps = body_view.die_steps(ch, small, medium)
    mine = spc.step_die(die, steps, ch) if die else ""
    return mine, usual if mine != usual else ""


def ends(ch, thing):
    """[(the dice of the hero, the usual ones or ""), ...]: one end, two of a double weapon."""
    get = thing.get if hasattr(thing, "get") else (lambda key, default="": getattr(thing, key, default))
    pairs = ((get("damage_small", ""), get("damage_medium", "")), (get("damage_small2", ""), get("damage_medium2", "")))
    return [shown(ch, small, medium) for small, medium in pairs if small or medium]


def text(tr, ch, thing):
    got = ends(ch, thing)
    mine = " / ".join(m for m, _u in got)
    if not any(u for _m, u in got):
        return mine
    return tr("dice.usual", dice=mine, usual=" / ".join(u or m for m, u in got))
