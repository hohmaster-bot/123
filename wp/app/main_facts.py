"""What the blocks of the new main screen ask of the sheet (package 94), without Qt: the window itself reads no rule module (D25)."""
from wp.core import bonuses as bo
from wp.core import effects as ef
from wp.model import actives as ac
from wp.model import derived_view as dv
from wp.model import items as itm
from wp.model import source_names as sn
from wp.model import sources
from wp.model import stance_view as stv
from wp.rules_data import rules as rd


def reached(ch, feat):
    return stv.reached(ch, feat)


def running(ch, sid):
    """The statuses of the sheet that this entry has switched on."""
    return ac.running(ch, sid)


def ability_mod(ch, ability):
    return dv.ability_mod(ch, ability)


def source_name(ch, src):
    return sn.name_of(ch, src) or src


def when_rows(ch, number):
    """The conditional bonuses of a number that the player typed himself."""
    return sources.when_rows(ch, number)


def bonus_kinds(name):
    """The kinds of a bonus by their shown name, the plain one first."""
    return sorted(bo.TYPES, key=lambda b: (b != bo.FLAT, name(b)))


def counter_of(item):
    """(now, most or None) of a counted thing, None = it is not counted."""
    return itm.counter_of(item)


def supplies(ch):
    """((iid, name, now, most or None), ...): what is counted in the harness and on the doll."""
    out = []
    for it in ch.items:
        got = itm.counter_of(it)
        if got is not None and itm.on_doll(it) and not it.destroyed:
            out.append((it.iid, it.name, int(got[0]), got[1]))
    return tuple(out)


def rounds_left(status):
    return status.remaining if status.duration == ef.TICKS else None


def using(ch):
    """The words and dice of the rule set of this hero."""
    return rd.using(ch)


def first_touch(ch, rid):
    """The first natural attack of the round goes against the touch AC: a status that says so is on and none was made yet."""
    from wp.model import touch_first
    return touch_first.now(ch, rid)
