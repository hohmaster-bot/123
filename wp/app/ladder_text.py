"""The hover of a side of the AC (package 81 B; RULES/defense_layers.md "The hover"): the ranges of the ENEMY's attack
roll total against this side, one line each, low to high, short names only. Qt-free; computed by core/ac_layers.
"""
from wp.core import ac as acm
from wp.core import ac_layers as acl
from wp.i18n import numbers as num

NL = "\n"
ARMOR, PARRY = "armor", "parry"


def _layer(parts, name):
    return sum(v for t, v in parts if t == name)


def _range(tr, lo, hi):
    if lo is None:
        return tr("ladder.upto", n=num.plain(hi))
    if hi is None:
        return tr("ladder.from", n=num.plain(lo))
    return num.plain(lo) if lo == hi else "%s\u2013%s" % (num.plain(lo), num.plain(hi))


def lines(tr, parts, parried=False):
    """One text line per range of this AC. parried: the armor layer holds the parry number: it is named "parry"."""
    out = []
    for r in acl.hover_ranges(parts):
        name = PARRY if parried and r.layer == ARMOR else r.layer
        out.append(tr("ladder.line", range=_range(tr, r.lo, r.hi), name=tr("ladder.layer." + name)))
    return out


def side(tr, melee, parry=None):
    """The lines of one side; a side with a second number (parry instead of armor) shows its list under a thin line."""
    out = lines(tr, melee)
    if parry is not None and acl.ac_total(parry) != acl.ac_total(melee):
        out += [tr("ladder.parry_title")] + lines(tr, parry, _layer(parry, acm.bo.ARMOR) != _layer(melee, acm.bo.ARMOR))
    return NL.join(out)


def titled(tr, sections):
    """((title, parts), ...) -> the lists one after another, each under its title (the flat-footed and the touch)."""
    out = []
    for title, parts in sections:
        out += [tr("ladder.title", name=title)] + lines(tr, parts)
    return NL.join(out)
