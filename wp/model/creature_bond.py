"""An animal bound to an ability of its owner (package 88 C2; RULES/summons.md "A bound animal"), read only. The ability says what the
bond gives (Feat.bond, data): "part": its BAB, saves and maximum HP are not lower than the owner's divided by this; "natural": a
formula, more natural armor; "btype": the bonuses of this type the owner has ON now act for the animal too; "below": a formula, its
CR has to be under it (a warning).

carrier(ch, cr): the ability, or None. floor(ch, cr, key): the lowest value of "bab" / "hp" / "fort" ... or None. bonuses(ch, cr).
"""
from wp.core import bonuses as bo
from wp.core import effects as ef
from wp.model import formulas as fx

PART, NATURAL, BTYPE, BELOW = "part", "natural", "btype", "below"
BAB, HP = "bab", "hp"


def carriers(ch):
    """The abilities that bind an animal."""
    return tuple(f for f in ch.feats if f.bond)


def carrier(ch, cr):
    return next((f for f in ch.feats if f.bond and f.fid == cr.bond), None) if cr.bond else None


def bound(ch, fid):
    """The animal of this ability, or None."""
    return next((c for c in ch.creatures if c.bond == fid), None) if fid else None


def _own(ch, key, btype):
    """The number of the owner; what the shared bonus gives is not counted: the animal has it itself."""
    from wp.model import classes as klass
    from wp.model import derived_view as dv
    if key == BAB:
        return klass.bab(ch)
    if key == HP:
        return dv.hp_max(ch)
    shared = bo.by_type(dv.all_bonuses(ch), bo.SAVE_PREFIX + key).get(btype, 0) + bo.by_type(dv.all_bonuses(ch), bo.SAVE).get(btype, 0)
    from wp.model import stats_view as stv
    return stv.save(ch, key).total - shared


def floor(ch, cr, key):
    f = carrier(ch, cr)
    row = dict(f.bond) if f is not None else {}
    part = fx.safe_value(row[PART], ch) if row.get(PART) else 0
    return _own(ch, key, row.get(BTYPE, "")) // part if part > 0 else None


def lifted(ch, cr, key, n):
    """The number of the card, not lower than the bond says."""
    low = floor(ch, cr, key)
    return n if low is None else low if n is None else max(n, low)


def bonuses(ch, cr):
    from wp.model import derived_view as dv
    f = carrier(ch, cr)
    if f is None:
        return ()
    row = dict(f.bond)
    more = fx.safe_value(row[NATURAL], ch) if row.get(NATURAL) else 0
    out = [bo.Bonus(more, bo.NATURAL, bo.AC, source=f.title or f.fid)] if more > 0 else []
    if row.get(BTYPE):
        out += [b for b in ef.bonuses_from(ch.statuses, dv.context(ch)) if b.btype == row[BTYPE]]
    return tuple(out)


def warned(ch, cr):
    """The limit its CR breaks, or None; a CR that is no number is not judged."""
    f = carrier(ch, cr)
    if f is None or not dict(f.bond).get(BELOW):
        return None
    limit = fx.safe_value(dict(f.bond)[BELOW], ch)
    top, _sep, low = str(cr.cr).strip().partition("/")
    if not top.isdigit() or low and not (low.isdigit() and int(low)):
        return None
    return limit if int(top) / (int(low) if low else 1) >= limit else None
