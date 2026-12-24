"""Which organisation is active (package 84 A2; the count: owner 2026-12-24, package 86): EVERY thing the character owns,
wherever it lies (doll, hands, load bearing, bag, base, base buffs), is either without a brand or of ONE organisation ->
its base bonus and the ticked lines work, as effects of an ordinary source. Not counted: destroyed things, things of
which nothing is left. Only
where the rule set has the brand line (Ranniag); elsewhere nothing is counted and the data stay. Qt-free."""
from wp.model import rule_set

ACTIVE, NO_THINGS, FOREIGN = "active", "none", "foreign"


def enabled(ch):
    return rule_set.brand_line(ch)


def counted(it):
    """A thing that speaks for its brand now."""
    if it.destroyed or it.quantity <= 0:
        return False
    use = it.usage
    if it.consumable and use is not None and use.charges_max > 0 and use.charges_current <= 0:
        return False
    return True                        # package 86: the place says nothing, everything owned counts


def of(ch, it):
    """The organisation of a thing, or None (no brand, a plain word, an organisation the character no longer has)."""
    oid = getattr(it, "org", "")
    return next((o for o in ch.organisations if o.oid == oid), None) if oid else None


def marked(ch):
    """[(thing, organisation)] of the counted things with a brand, by organisation."""
    if not enabled(ch):
        return []
    pairs = [(it, of(ch, it)) for it in ch.items if counted(it)]
    order = [o.oid for o in ch.organisations]
    return sorted((p for p in pairs if p[1] is not None), key=lambda p: order.index(p[1].oid))


def _found(ch):
    """The ids of the organisations among the counted things. Asked many times per redraw, so one pass and no sorting
    (package 86: a full bag counts too)."""
    if not ch.organisations or not enabled(ch):
        return frozenset()
    ids = {o.oid for o in ch.organisations}
    return {it.org for it in ch.items if it.org in ids and counted(it)}


def active(ch):
    found = _found(ch)
    if len(found) != 1:
        return None
    return next(o for o in ch.organisations if o.oid in found)


def state(ch, org):
    found = _found(ch)
    if not found:
        return NO_THINGS
    if found == {org.oid}:
        return ACTIVE
    return FOREIGN if found - {org.oid} else NO_THINGS


def lines(org):
    """The lines that count: ticked by the player."""
    return tuple(x for x in org.lines if x.lid in org.ticked)


def sources(ch):
    """[(source id, effects)] of the active organisation (derived_view.other_sources)."""
    org = active(ch)
    if org is None:
        return []
    effects = tuple(org.effects) + tuple(e for x in lines(org) for e in x.effects)
    return [(org.oid, effects)] if effects else []


def carriers(ch):
    """The triggers of the active organisation's ticked lines (model/trigger_view.py)."""
    org = active(ch)
    return [] if org is None else [("org:" + org.oid, tuple(t for x in lines(org) for t in x.triggers))]


def chance(ch):
    """The chance in per cent that a thing loses no HP at the end of a mission: the largest one, never added."""
    org = active(ch)
    return max([x.chance for x in lines(org)] if org else [0], default=0)
