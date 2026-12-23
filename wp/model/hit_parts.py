"""A hit from parts (package 73, UI/DESIGN_SYSTEM.md 10.3 and L1; RULES/resources.md "A hit from parts").

One hit = several rows. A row = (number, tag, tag, ...): a tag is a damage type ("fire") or a stat with the kind of the
loss ("str:damage", "dex:drain", "con:other"; "str" alone = damage). A row without a stat goes to HP; a row with a stat
goes to that stat. Rows are plain tuples: the command parameter, the journal and the window use the same form.

parse(rows) -> (Row, ...) or HitError.
reduced(ch, rows, skip, given) -> (RowResult, ...): each row gets ONE flat reduction, the biggest of DR (a physical type
    among its types; an entry that names the type as its bypass does not count, Q504) and the resistance to each of its types (defense_view.best_flat), and the signed percent of its
    types (the larger absolute value, like several sources of one type). A row without a type has no reduction (Q504).
    The effect "damage_taken" (packages 81, 83 A4) joins the amount of ONE row before every reduction: the first row
    with damage that goes to HP, or the first stat row when the hit has no such row.
relevant(ch, rows) -> the reduction keys that could work for these rows (what the gear button offers).
balance_extra(rows) -> the balance the stat rows take: 2 x damage, 3 x drain (RULES/stats.md); "other" takes none (Q505).
"""
from dataclasses import dataclass
from typing import Tuple

from wp.core import bonuses as bo
from wp.core import damage as dm
from wp.model import defense_view as dfv
from wp.model import sheet_targets as stg
from wp.model.character import ABILITIES
from wp.rules_data import rules as rd

DAMAGE, DRAIN, OTHER = "damage", "drain", "other"
KINDS = (DAMAGE, DRAIN, OTHER)
SEP = ":"


class HitError(ValueError):
    """A row that is no part of a hit: reason (an i18n id) and its values."""

    def __init__(self, text, reason, values=()):
        super().__init__(text)
        self.reason, self.values = reason, tuple(values)


@dataclass(frozen=True)
class Row:
    amount: int
    types: Tuple[str, ...] = ()
    stat: str = ""
    kind: str = ""


@dataclass(frozen=True)
class RowResult:
    row: Row
    after: int                         # what is left after the reductions
    key: str = ""                      # the flat reduction that worked: "dr", "resist:<type>", "" = none
    value: int = 0
    percent_key: str = ""              # "percent:<type>" when a percent modifier worked
    percent: int = 0
    dr: Tuple = ()                     # package 74: ((value, bypass text, fate, type), ...) of the DR entries (dr_fates)
    added: int = 0                     # package 81: "damage taken" joined this row (before every reduction, pkg 83)


def stat_tag(stat, kind=DAMAGE):
    return stat + SEP + kind


def _row(raw):
    if not isinstance(raw, (tuple, list)) or not raw or isinstance(raw[0], bool) or not isinstance(raw[0], int):
        raise HitError("a row is (number, tags)", "damage_must_0")
    if raw[0] < 0:
        raise HitError("damage must be >= 0", "damage_must_0")
    types, stat, kind = [], "", ""
    for tag in raw[1:]:
        head, _, tail = str(tag).partition(SEP)
        if head in ABILITIES and (tail or DAMAGE) in KINDS:
            if stat:
                raise HitError("two stats in one row", "hit_two_stats")
            stat, kind = head, tail or DAMAGE
        elif tag in dfv.TYPES or tag == dm.PHYSICAL:
            if tag not in types:
                types.append(tag)
        else:
            raise HitError("unknown tag %r" % (tag,), "unknown_damage_type", (tag,))
    return Row(raw[0], tuple(types), stat, kind)


def parse(rows):
    return tuple(_row(r) for r in rows)


def _percent(ch, types, skip, given):
    """(key, signed %) of a row: one value per row, the larger absolute value (equal + and - -> 0)."""
    vals = {}
    for t in types:
        m = 0 if (dfv.PERCENT + t) in skip else dfv.modifier(ch, t)
        vals[dfv.PERCENT + t] = m or int(given.modifier.get(t, 0))
    best = bo.winner(max([0] + list(vals.values())), min([0] + list(vals.values())))
    return (next(k for k, v in vals.items() if v == best), best) if best else ("", 0)


def _plain(row, given):
    return max([0] + [int(given.percent.get(t, 0)) for t in row.types])


def _added(ch, rows):
    """(index of the row, number) of the "damage taken" of this hit: the first row with damage that goes to HP; a hit
    on stats only: the first stat row with damage; else nothing."""
    number = max(0, stg.value(ch, stg.DAMAGE_TAKEN))
    main = [i for i, r in enumerate(rows) if not r.stat and r.amount] or [i for i, r in enumerate(rows) if r.amount]
    if not number or not main:
        return -1, 0
    return main[0], number


def reduced(ch, rows, skip=(), given=None):
    given = given or dm.Reductions()
    out = []
    at, number = _added(ch, rows)
    for i, row in enumerate(rows):
        extra = number if i == at else 0
        key, value = dfv.best_flat(ch, row.types, skip, given)
        pkey, pct = _percent(ch, row.types, skip, given)
        one = dm.Reductions(percent={"": _plain(row, given)},
                            flat={"": value}, modifier={"": pct}, order=tuple(ch.rules_settings.damage_order))
        out.append(RowResult(row, dm.reduce_part(dm.DamagePart(row.amount + extra, ""), one), key, value, pkey, pct,
                             dfv.dr_fates(ch, row.types, skip, key), extra))
    return tuple(out)


def relevant(ch, rows):
    """((key, value), ...) of every reduction of the sheet that fits a type of these rows."""
    types = []
    for row in rows:
        types += [t for t in row.types if t not in types]
    out = []
    best = max([0] + [dfv.dr_for(ch, row.types) for row in rows])
    if best:
        out.append((dfv.DR, best))
    out += [(stg.RESIST + t, dfv.resist(ch, t)) for t in types if dfv.resist(ch, t)]
    out += [(dfv.PERCENT + t, dfv.modifier(ch, t)) for t in types if dfv.modifier(ch, t)]
    return tuple(out)


def balance_extra(ch, results):
    per = {DAMAGE: int(rd.const("balance.per_ability_damage", ch)), DRAIN: int(rd.const("balance.per_ability_drain", ch))}
    return sum(per.get(r.row.kind, 0) * r.after for r in results if r.row.stat)
