"""The wizard's tower (package 86 W, [OWNER] + the class text, RULES/classes.md). A tower bonus is a base record with
the tag "tower" (the ten ids of the items catalog stay). It acts when it is finished (mana_missing 0) AND the player is
in the tower; the slots stay taken either way. "In the tower" is a status (source_ref "tower:"); a character without
that status (a file made before the switch) is in the tower."""
from wp.model import items as itm
from wp.model.gear_view import TOWER_TAG

SOURCE = "tower:"


def is_bonus(it):
    return TOWER_TAG in it.tags and itm.immaterial(it)


def bonuses(ch):
    return [it for it in ch.items if is_bonus(it)]


def status(ch):
    return next((s for s in ch.statuses if s.source_ref == SOURCE), None)


def inside(ch):
    st = status(ch)
    return True if st is None else bool(st.active)


def off(ch, it):
    """A tower bonus that counts nothing now: not finished, or the player is away."""
    return is_bonus(it) and (it.mana_missing > 0 or not inside(ch))
