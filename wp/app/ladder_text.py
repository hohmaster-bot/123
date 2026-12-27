"""The hover of a side of the AC (package 81 B; RULES/defense_layers.md "The hover"): the ranges of the ENEMY's attack
roll total against this side, one row each, low to high, short names only. Qt-free; computed by core/ac_layers.
"""
from wp.app import small_card as sc
from wp.core import ac as acm
from wp.core import ac_layers as acl
from wp.i18n import numbers as num

ARMOR, PARRY, HIT = "armor", "parry", "hit"


def _layer(parts, name):
    return sum(v for t, v in parts if t == name)


def _range(tr, lo, hi):
    if lo is None:
        return tr("ladder.upto_negative" if hi < 0 else "ladder.upto", n=num.plain(hi))     # never "-2-"
    if hi is None:
        return tr("ladder.from", n=num.plain(lo))
    return num.plain(lo) if lo == hi else "%s\u2013%s" % (num.plain(lo), num.plain(hi))


def _keyed(parts, parried):
    """((the name of the step, its range), ...) low to high. parried: the armor layer holds the parry number: it is named "parry"."""
    return tuple((PARRY if parried and r.layer == ARMOR else r.layer, r) for r in acl.hover_ranges(parts))


def _merged(first, second):
    """The names of both lists in one order: a step of the second list only stands behind the one it follows there."""
    out = [k for k, _r in first]
    last = -1
    for k, _r in second:
        if k in out:
            last = max(last, out.index(k))
        else:
            last += 1
            out.insert(last, k)
    if PARRY in out and ARMOR in out:              # the parry stands in the place of the armor
        out.remove(PARRY)
        out.insert(out.index(ARMOR) + 1, PARRY)
    return out


def side(tr, name, melee, parry=None, notes=()):
    """The card of one side (package 93 3.3): the side and its numbers, then ONLY the ladder: a row for each step that exists;
    a second column when the parry gives another number. notes: the situational lines, last."""
    columns = [_keyed(melee, False)]
    totals = [acl.ac_total(melee)]
    if parry is not None and acl.ac_total(parry) != totals[0]:
        columns.append(_keyed(parry, _layer(parry, acm.bo.ARMOR) != _layer(melee, acm.bo.ARMOR)))
        totals.append(acl.ac_total(parry))
    rows = [sc.Row(("", tr("ladder.column.usual"), tr("ladder.column.parry")))] if len(columns) > 1 else []
    found = [dict(c) for c in columns]
    for key in _merged(*(columns if len(columns) > 1 else columns + [()])):
        rows.append(sc.Row((tr("ladder.layer." + key),) + tuple(
            _range(tr, f[key].lo, f[key].hi) if key in f else sc.NONE for f in found), key == HIT))
    return sc.Card((name[:1].upper() + name[1:],) + tuple(num.plain(n) for n in totals), tuple(rows), tuple(notes))


def modes(tr, sections):
    """((name, parts), ...) -> one card under another (the flat-footed and the touch)."""
    cards = [side(tr, name, parts) for name, parts in sections]
    return cards[0]._replace(more=tuple(cards[1:])) if cards else None
