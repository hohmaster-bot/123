"""The price of a stance (package 83 D2, RULES/combat.md "Stances"): paid when the stance is taken, one of the listed
resources. Never refused: what there is, is taken, and the shortage is said."""
from dataclasses import replace

from wp.model import restores as rst

SHORT = "stance_short"
COUNTERS = ("balance", "spirit", "mana")
BP = "bp"
GROUP = "group:"


def _pool(ch, feat, ref):
    own = "%s:%s" % (feat.source, ref) if feat.source.startswith(GROUP) else ""
    for test in (lambda p: p.source == own, lambda p: p.pid == ref, lambda p: p.source.endswith(":" + ref),
                 lambda p: p.name == ref):
        got = next((p for p in ch.pools if test(p)), None)
        if got is not None:
            return got
    return None


def options(ch, feat):
    """((key, amount, pool name, how much there is), ...) of a stance feat."""
    from wp.model import pool_view as pv
    out = []
    for key, amount in feat.stance_price:
        if key in COUNTERS:
            out.append((key, amount, "", rst.get(ch, key)[0]))
        elif key == BP:
            out.append((key, amount, "", ch.bp_current))
        else:
            p = _pool(ch, feat, key)
            out.append((key, amount, p.name if p else key, pv.current(ch, p) if p else 0))
    return tuple(out)


def pay(ch, feat, key=""):
    """(character, info) with the chosen option taken ("" or unknown = the first one)."""
    rows = options(ch, feat)
    if not rows:
        return ch, {}
    key, amount, name, have = next((r for r in rows if r[0] == key), rows[0])
    took = max(0, min(amount, have))
    info = {"paid": key, "paid_amount": took, "paid_name": name}
    if have < amount:
        info["warnings"] = ((SHORT, amount, max(0, have)),)
    if not took:
        return ch, info
    if key in COUNTERS:
        return rst.put(ch, key, have - took), info
    if key == BP:
        return replace(ch, bp_current=have - took), info
    p = _pool(ch, feat, key)
    return rst.put(ch, rst.POOL + p.pid, have - took), info
