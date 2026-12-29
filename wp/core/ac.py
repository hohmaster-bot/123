"""Armor class by attack direction (RULES/defense.md "Positioning", gear.md overload).

  FRONT        full AC.
  FLANK        no Dex bonus and no dodge (package 81 A3: a flanked character loses its dodge; a low-Dex penalty
               stays); shield side: the shield bonus is ignored (option flank_drops_shield, default on).
  FLAT_FOOTED  no Dex bonus and no dodge (a low-Dex penalty stays); shield only from the shield side.
  PARRY        front only: armor slot uses max(armor, parry).
  TOUCH        ignores natural armor, shield, parry and armor; only the armor's touch bonus counts.
Overload caps Dex + dodge at +2. The shield bonus can be switched off.
"""
from dataclasses import dataclass, field
from typing import Optional, Tuple

from wp.core import bonuses as bo
from wp.rules_data import rules as rd

# rule numbers that were inline literals (package 20: data, wp/rules_data/constants.json)
ODD_LEVEL_STEP = rd.ref("ac.odd_level_step")   # parry +1 per this many levels from level 3

BASE_AC = rd.ref("ac.base")
OVERLOAD_DODGE_CAP = rd.ref("ac.encumbrance_dodge_cap")

FRONT = "front"
FLANK = "flank"
FLAT_FOOTED = "flat_footed"
PARRY = "parry"
TOUCH = "touch"


@dataclass(frozen=True)
class AcInput:
    dex_mod: int = 0
    armor: int = 0                 # worn armor bonus
    parry: int = 0                 # parry value (same type as armor)
    natural: int = 0
    natural_more: int = 0          # queue task 40: the enhancement of the natural armor, added to the largest natural armor
    natural_bonus: int = 0         # Q710: the natural armor of a spell (Animal Growth), added to the own one as well
    shield: int = 0
    size_mod: int = 0
    max_dex: Optional[int] = None  # armor max Dex, None = no cap
    overloaded: bool = False           # package 61: the heavy load or above (Dex + dodge capped)
    shield_enabled: bool = True    # UI toggle (also off after an attack with the shield)
    flank_drops_shield: bool = True    # checkbox: in FLANK mode the shield is dropped (attacker "may")
    touch_armor: int = 0           # worn armor bonus to TOUCH AC only (armor layer in TOUCH mode)
    bonuses: Tuple[bo.Bonus, ...] = field(default_factory=tuple)  # effects on AC
    touch_shield: bool = False         # package 87A2: the shield bonus counts for the touch AC too
    blocked: frozenset = frozenset()   # bonus types whose POSITIVE values are dropped ("any" = all; package 13 B)


# Parry from armor proficiency (training.md [OWNER pkg 4]): none 0, light 2, medium 4, heavy 6,
# plus 1 on every odd level from 3 (3, 5, 7, ...; level 1 does not count, owner Q27),
# plus 2 for the "tower shields" proficiency grade. Parry comes from PROFICIENCY, not from an item.
ARMOR_GRADE_PARRY = rd.ref("ac.armor_grade_parry")
TOWER_GRADE = "tower"
TOWER_GRADE_PARRY = rd.ref("ac.tower_grade_parry")


def odd_level_parry(level):
    return max(0, (int(level) - 1) // ODD_LEVEL_STEP)


def base_parry(armor_grade, level, shield_grade="none"):
    tower = TOWER_GRADE_PARRY if shield_grade == TOWER_GRADE else 0
    return ARMOR_GRADE_PARRY[armor_grade] + odd_level_parry(level) + tower


def _blocked(inp, btype):
    return "any" in inp.blocked or btype in inp.blocked


def _dex(inp):
    d = inp.dex_mod
    if inp.max_dex is not None:
        d = min(d, inp.max_dex)
    if _blocked(inp, bo.DODGE):        # dodge blocked: the positive Dex part of the dodge layer goes too
        d = min(0, d)
    return d


# Layer order of the defense ladder (RULES/defense_layers.md). Base = 10 + PENALTY (the sum of all
# negative parts, <= 0); the layers follow the base, never below 0. "flat" (after armor) holds only
# positive untyped bonuses and positive types without their own layer.
PENALTY = "penalty"
LAYER_TYPES = ("size", bo.DODGE, "insight", bo.MORALE, "competence", "luck", "circumstance",
               bo.DEFLECTION, bo.SHIELD, bo.ARMOR, bo.FLAT, bo.NATURAL)
TYPED_LAYERS = tuple(t for t in LAYER_TYPES if t != bo.FLAT)


def parts(inp, mode=FRONT, from_shield_side=False):
    """AC as ((PENALTY, p), (layer, value), ...): p <= 0 lowers the base (base = 10 + p), then the
    layers in LAYER_TYPES order, each >= 0. The sum of all entries = AC - 10.
    dodge = dodge bonuses + Dex mod (they add up); a negative sum goes to the penalty (defense_layers.md).
    Flat-footed: the POSITIVE parts (dodge bonuses, Dex bonus) are lost, penalties stay.
    armor holds max(armor, parry) in PARRY mode, plus enhancement bonuses to AC (owner, Q26)."""
    if mode not in (FRONT, FLANK, FLAT_FOOTED, PARRY, TOUCH):
        raise ValueError("unknown AC mode: %r" % (mode,))
    use_shield = inp.shield_enabled
    if mode == FLANK and inp.flank_drops_shield:
        use_shield = False
    if mode == FLAT_FOOTED and not from_shield_side:
        use_shield = False
    return layer_parts(inp, use_parry=mode == PARRY, use_shield=use_shield, lose_dex=mode in (FLAT_FOOTED, FLANK),
                       touch=mode == TOUCH, cell=MODE_CELL.get(mode))


def _mode_cells():
    """The AC cell each old mode is a preset of (wp/rules_data/ac_zones.json "presets"; touch counts as the front)."""
    import io
    import json
    import os
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "rules_data", "ac_zones.json")
    with io.open(path, encoding="utf-8") as f:
        cells = json.load(f)["cells"]
    out = {m: c for c, spec in cells.items() for m in spec.get("presets", ())}
    out.setdefault(TOUCH, out.get(FRONT))
    return out


MODE_CELL = _mode_cells()


def _counts(b, drop, cell, touch_drop):
    """A cell-scoped bonus (package 24 B2) counts only in its cells (touch AC still drops armor / shield types); an
    unscoped one unless its type is dropped."""
    if b.cells:
        return cell is not None and str(cell) in b.cells and b.btype not in touch_drop
    return b.btype not in drop


TOUCH_DROP = frozenset({bo.ARMOR, bo.NATURAL, bo.SHIELD, bo.ENHANCEMENT})


def layer_parts(inp, use_parry=False, use_shield=True, lose_dex=False, touch=False, cell=None):
    """The ladder for explicit flags (the modes above and the AC cells, package 23 D, ac_zones.py). cell: the AC cell
    id for cell-scoped bonuses (package 24 B2); None = only unscoped bonuses."""
    armor_value = max(inp.armor, inp.parry) if use_parry else inp.armor
    drop, touch_drop = set(), frozenset()
    if touch:
        touch_drop = TOUCH_DROP - {bo.SHIELD} if inp.touch_shield else TOUCH_DROP
        drop |= touch_drop
    if not use_shield:
        drop.add(bo.SHIELD)

    items = [bo.Bonus(armor_value, bo.ARMOR, bo.AC, source="armor/parry"),
             bo.Bonus(inp.natural, bo.NATURAL, bo.AC, source="natural"),
             bo.Bonus(inp.shield, bo.SHIELD, bo.AC, source="shield")]
    items += [b for b in inp.bonuses if bo.applies(b, bo.AC)]
    items = [b for b in items if _counts(b, drop, cell, touch_drop)]
    blk = inp.blocked
    if blk:                            # block effects: positive values of blocked types go, penalties stay
        items = [b for b in items if not (b.value > 0 and ("any" in blk or b.btype in blk))]
    if touch and inp.touch_armor > 0:
        # armor "touch AC" column: the only armor part of the touch AC (package 9 H)
        items.append(bo.Bonus(inp.touch_armor, bo.ARMOR, bo.AC, source="armor touch"))

    if lose_dex:
        # only the positive parts go: low-Dex penalty and dodge penalties stay
        dex_dodge = min(0, _dex(inp)) + sum(min(0, int(b.value)) for b in items if b.btype == bo.DODGE)
    else:
        dex_dodge = _dex(inp) + bo.stack([b for b in items if b.btype == bo.DODGE])
        if inp.overloaded:
            dex_dodge = min(dex_dodge, OVERLOAD_DODGE_CAP)

    values = {}
    for t in TYPED_LAYERS:
        if t == "size":
            size = min(0, inp.size_mod) if _blocked(inp, "size") else inp.size_mod
            values[t] = size + bo.stack([b for b in items if b.btype == "size"])
        elif t == bo.DODGE:
            values[t] = dex_dodge
        elif t == bo.ARMOR:
            values[t] = (bo.stack([b for b in items if b.btype == bo.ARMOR])
                         + bo.stack([b for b in items if b.btype == bo.ENHANCEMENT]))
        elif t == bo.NATURAL:
            values[t] = bo.stack([b for b in items if b.btype == t]) + (0 if touch or _blocked(inp, bo.ENHANCEMENT) else inp.natural_more)
            values[t] += 0 if touch or _blocked(inp, bo.NATURAL) else inp.natural_bonus
        else:
            values[t] = bo.stack([b for b in items if b.btype == t])
    # untyped: positives to "flat", negatives to the penalty; other types without a layer (sacred,
    # profane...): stacked per type, a positive result to "flat", a negative one to the penalty
    flat = sum(max(0, int(b.value)) for b in items if b.btype == bo.FLAT)
    penalty = sum(min(0, int(b.value)) for b in items if b.btype == bo.FLAT)
    for t in {b.btype for b in items} - set(TYPED_LAYERS) - {bo.FLAT, bo.ENHANCEMENT}:
        v = bo.stack([b for b in items if b.btype == t])
        flat, penalty = flat + max(0, v), penalty + min(0, v)
    penalty += sum(min(0, v) for v in values.values())
    return ((PENALTY, penalty),) + tuple((t, flat if t == bo.FLAT else max(0, values[t])) for t in LAYER_TYPES)


def ac(inp, mode=FRONT, from_shield_side=False):
    """AC for one attack direction = base (10 + penalty) + the sum of the layers."""
    return BASE_AC + sum(v for _, v in parts(inp, mode, from_shield_side))


def all_modes(inp, from_shield_side=False):
    return {m: ac(inp, m, from_shield_side) for m in (FRONT, FLANK, FLAT_FOOTED, PARRY, TOUCH)}
