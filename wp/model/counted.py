"""A status for N attacks (package 84; RULES/buffs.md "A status for N attacks"). Status.attacks > 0 = it goes after so
many attacks; Status.attack_group = only attacks with a weapon used in that group / style count ("" = any attack).

An attack that does not count takes nothing and gets nothing: the numbers of an attack are read from view(ch, gid), where
the counted statuses of another group are switched off. While a counted status that fits takes the iterative penalty
away, the counted attack does not move the series either. gid = the group the weapon is used in by this attack (of a
technique: its own group); None = an attack with no weapon record (a maneuver with bare hands). Pure reads."""
from dataclasses import replace

from wp.core import effects as ef
from wp.core import weapons as wpn

NO_ITERATIVE = "no_iterative"


def is_counted(st):
    return st.attacks > 0


def left(st):
    """The attacks still to come (the player may set any number by hand)."""
    return max(0, st.attacks - st.attacks_used)


def fits(ch, st, gid):
    want = st.attack_group
    if not want:
        return True
    if gid is None:
        return False
    if gid == want:
        return True
    catalog = ch.weapon_catalog()
    return gid in catalog and want in wpn.ancestors(catalog, gid)       # a variety inside the group


def _switched(ch, keep):
    """ch with the effective counted statuses that keep() refuses switched off."""
    out, changed = [], False
    for s in ch.statuses:
        if is_counted(s) and ef.is_effective(s) and not keep(s):
            s, changed = replace(s, active=False), True
        out.append(s)
    return replace(ch, statuses=tuple(out)) if changed else ch


def view(ch, gid):
    """The character as an attack with a weapon of the group gid sees it."""
    return _switched(ch, lambda s: fits(ch, s, gid))


def free(ch):
    """The character as a free attack sees it: no counted status at all (it takes nothing and gets nothing); only what lasts for ONE roll
    to hit (Status.one_roll, package 95R: "the next attack roll") acts on it."""
    return _switched(ch, lambda s: s.one_roll)


def once(ch):
    """Is something on that only the next single roll to hit has (package 95R, True Strike)?"""
    return any(s.one_roll and is_counted(s) and ef.is_effective(s) for s in ch.statuses)


def later(ch):
    """The character as the second and every further roll of one press sees it."""
    return _switched(ch, lambda s: not s.one_roll)


def holds_series(ch, gid):
    """True: a counted status that fits takes the iterative penalty away, so this attack does not move the series."""
    return any(is_counted(s) and ef.is_effective(s) and fits(ch, s, gid)
               and (s.ignores_iterative or any(e.target == NO_ITERATIVE for e in s.effects)) for s in ch.statuses)


def after_attack(ch, gid, hits=True, free=False):
    """One press = one attack: every counted status that fits gives 1 away; at 0 it goes. hits = False: a maneuver without a roll to hit
    leaves what waits for one; free = True: a free attack takes only that."""
    out, changed = [], False
    for s in ch.statuses:
        if is_counted(s) and ef.is_effective(s) and fits(ch, s, gid) and (hits if s.one_roll else not free):
            s = ef.deactivate(s) if left(s) <= 1 else replace(s, attacks_used=s.attacks_used + 1)
            changed = True
        out.append(s)
    return replace(ch, statuses=tuple(out)) if changed else ch


def new_round(ch):
    """(ch, the names that ended): a status 'only in this round' goes at the next round."""
    ended = tuple(s.name for s in ch.statuses if s.this_round and ef.is_effective(s))
    if not ended:
        return ch, ()
    return replace(ch, statuses=tuple(ef.deactivate(s) if s.this_round and ef.is_effective(s) else s
                                      for s in ch.statuses)), ended


def end_combat(statuses):
    """The end of combat takes every status for N attacks (and 'only in this round') away."""
    return tuple(ef.deactivate(s) if s.active and (is_counted(s) or s.this_round) else s for s in statuses)
