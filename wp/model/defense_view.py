"""DR, resistances and spell resistance from the sheet's effects (package 16 D; RULES/resources.md "Damage").

Effect targets: "dr" (value; Effect.note = the bypass text), "resist:<damage type>" (value), "spell_resistance" (value). Sources: anything that carries effects (race /
template, feats, worn items, consumable statuses, statuses, injuries), active by the rules of that source.
Stacking: the normal typed-bonus rules per target (same type -> larger wins; flat adds), bonuses.stack.
Damage types are data (wp/catalog/data/damage_types.json). DR works on the physical types only.
Bypass (package 74, owner Q504): a bypass text that names a physical type ("bludgeoning", in any of its words: "bypass"
of damage_types.json) = a part of THAT type ignores this DR entry; every other text (cold iron, magic) is narrative.
dr_for(ch, types) = the DR of one part, dr_fates(ch, types, skip) = what became of every DR entry in it and why.
best_flat(ch, types, skip): the flat reduction of one part of a hit (model/hit_parts.py): the larger of DR (physical
types) and resist:<type> (one reduction per part, the rule "overlap is not modelled"; assumption Q119), minus the keys in
`skip` (the player's choice before the hit: "dr", "resist:fire"...).
"""
import re
from dataclasses import dataclass
from typing import Dict, Tuple

from wp.core import bonuses as bo
from wp.core import damage as dm
from wp.core.effects import REPLACE
from wp.model import blocks as blk
from wp.model import derived_view as dv
from wp.model import sheet_targets as stg

DR = "dr"
SR = "spell_resistance"


def _load():
    """Damage types from the catalog file of kind "damage_types" (package 18)."""
    from wp.catalog import store as cs
    cat = cs.load_shipped("damage_types")
    types = tuple(e["id"] for e in cat.entries)
    physical = {e["id"] for e in cat.entries if e.get("physical")} | set(cat.meta.get("also_physical", ()))
    words = {e["id"]: tuple(w.lower() for w in e.get("bypass", ())) for e in cat.entries if e.get("bypass")}
    return types, frozenset(physical), words


TYPES, PHYSICAL, BYPASS = _load()
WORDS = re.compile(r"[^\W\d_]+")        # the words of a bypass text


def bypass_types(note):
    """The physical damage types a bypass text names: a word that begins with one of their beginnings."""
    words = WORDS.findall(str(note).lower())
    return tuple(t for t, starts in BYPASS.items() if any(w.startswith(starts) for w in words))


@dataclass(frozen=True)
class DefenseView:
    dr: int
    dr_entries: Tuple[Tuple[str, int, str, bool], ...]  # (source id, value, bypass text, stacks)
    resist: Dict[str, int]                              # damage type -> value (only types with a value)
    resist_entries: Dict[str, Tuple[Tuple[str, int, str], ...]]
    spell_resistance: int
    sr_entries: Tuple[Tuple[str, int, str], ...]
    percent: Tuple[Tuple[str, int], ...] = ()          # (damage type, signed %) for types with a value


PERCENT = "percent:"


def _values(ch, target):
    return [v for _, v, _ in stg.entries(ch, target)]


def resist(ch, dtype):
    """Resistances NEVER stack: the larger wins (package 17, Q115)."""
    return max([0] + _values(ch, stg.RESIST + dtype))


def dr_entries(ch):
    """(source, value, bypass text, stacks) of every DR effect."""
    ctx = dv.context(ch)
    return tuple((src, e.resolve(ctx), e.note, e.stacks) for src, e in blk.active_effects(ch) if e.target == DR)


def _total(entries):
    return max(0, max([0] + [v for _, v, _, s in entries if not s]) + sum(v for _, v, _, s in entries if s))


def dr(ch):
    """Total DR = the largest NON-stacking entry + the sum of the stacking entries (package 17, Q115): the number of
    the sheet, for a part that no entry lets through (dr_for)."""
    return _total(dr_entries(ch))


def passes(note, types):
    """The type of these that goes through a DR with this bypass text, or ""."""
    names = bypass_types(note)
    return next((t for t in types if t in names), "")


def dr_for(ch, types):
    """The DR of one part of a hit: 0 without a physical type, else the total of the entries its types do not bypass."""
    if not any(t in PHYSICAL for t in types):
        return 0
    return _total([(src, v, note, s) for src, v, note, s in dr_entries(ch) if not passes(note, types)])


WORKS, BYPASSED, SMALLER, OFF, NO_TYPE, OTHER_TYPE, RESISTED = ("works", "bypassed", "smaller", "off", "no_type",
                                                                "other_type", "resisted")


def dr_fates(ch, types, skip=(), key=DR):
    """((value, bypass text, fate, type), ...) of every DR entry for one part; key = the reduction that worked in it."""
    entries = [(v, note, stacks, passes(note, types)) for _src, v, note, stacks in dr_entries(ch) if v > 0]
    top = max([v for v, _note, stacks, by in entries if not stacks and not by], default=0)     # one of these works
    out = []
    for v, note, stacks, by in entries:
        if not any(t in PHYSICAL for t in types):
            fate = OTHER_TYPE if types else NO_TYPE
        elif DR in skip:
            fate = OFF
        elif by:
            fate = BYPASSED
        elif not stacks and v != top:
            fate = SMALLER
        else:
            fate = WORKS if key == DR else RESISTED
            top = top if stacks else 0
        out.append((v, note, fate, by))
    return tuple(out)


def modifier(ch, dtype):
    """Signed percent modifier of one damage type (effects "percent:<type>"): one value per type; with several
    sources the larger absolute value wins (equal + and - -> 0, like typed bonuses); never below -100."""
    vs = _values(ch, PERCENT + dtype)
    return max(-100, bo.winner(max([0] + vs), min([0] + vs)))


def spell_resistance(ch):
    """Like the DR (Q709): the largest one, plus those that are marked as stacking. "replace" (a brand) never adds."""
    ctx = dv.context(ch)
    return _total([(src, e.resolve(ctx), e.note, e.stacks and e.note != REPLACE) for src, e in blk.active_effects(ch) if e.target == SR])


def defense_view(ch):
    res = {t: resist(ch, t) for t in TYPES}
    mods = {t: modifier(ch, t) for t in TYPES}
    return DefenseView(dr=dr(ch), dr_entries=dr_entries(ch), percent=tuple((t, v) for t, v in mods.items() if v),
                       resist={t: v for t, v in res.items() if v},
                       resist_entries={t: stg.entries(ch, stg.RESIST + t) for t in TYPES if stg.entries(ch, stg.RESIST + t)},
                       spell_resistance=spell_resistance(ch), sr_entries=stg.entries(ch, SR))


GIVEN = "given"                        # the key of a value typed by the caller


def best_flat(ch, types, skip=(), given=None):
    """Package 73 (L1): the ONE flat reduction of a part with several types: (key, value), the biggest of DR (dr_for: with a
    physical type among them), resist:<type> of each of them and the caller's own value; ("", 0) when there is none."""
    flat = dict((given or dm.Reductions()).flat)
    found = [(DR, dr_for(ch, types))] if DR not in skip else []
    for t in types:
        if stg.RESIST + t not in skip:
            found.append((stg.RESIST + t, resist(ch, t)))
        found.append((GIVEN, int(flat.get(t, 0))))
    key, value = max(found, key=lambda x: x[1], default=("", 0))
    return (key, value) if value > 0 else ("", 0)
