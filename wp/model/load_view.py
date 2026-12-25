"""Carried weight, bag and load (RULES/gear.md "Weight", "Bag"). Computed on read (D6).
Split out of derived_view (module size); derived_view re-exports these names."""
from dataclasses import dataclass

from wp.core import decimals as dc
from wp.core import derived as cdv
from wp.model import derived_view as dv
from wp.model import items as itm


def in_bag(it):
    """Bag = carried, not worn, not in the hands, not a weapon (gear.md "Bag")."""
    return not itm.at_base(it) and not itm.worn(it) and it.kind != "weapon" and not it.pouch   # pkg 52: the unload is worn


def bag_weight_l(ch):
    return dc.tidy(sum(itm.weight_l(it) for it in ch.items if in_bag(it)) + food_weight_l(ch) + folded_l(ch))


def folded_l(ch):
    """Package 89B: the companions that are switched off lie in the bag (Creature.weight_off)."""
    if not ch.creatures:
        return 0
    from wp.model import creature_gear
    return creature_gear.bulk_off(ch)


def food_weight_l(ch):
    """Package 69: the food of the line "Eda": pieces x the weight of one piece; it lies in the bag."""
    return max(0, ch.food_count) * max(0, ch.food_weight_l)


def carried_weight_l(ch):
    """Carried weight; the bag counts unless ignore_bag_weight is on (package 8 E)."""
    return dc.tidy(sum(itm.weight_l(it) for it in ch.items
                       if not itm.at_base(it) and not (ch.ignore_bag_weight and in_bag(it)))
                   + (0 if ch.ignore_bag_weight else food_weight_l(ch) + folded_l(ch)))


@dataclass(frozen=True)
class WeightView:
    carried_l: float
    bag_l: float
    ignore_bag_weight: bool
    load: str


def condition_tags(ch):
    """Display-only condition tags (package 9 E) for the UI icons; no calculation reads them."""
    return {"items": {it.iid: it.condition_tag for it in ch.items},
            "statuses": {s.sid: s.condition_tag for s in ch.statuses},
            "feats": {f.fid: f.condition_tag for f in ch.feats}}


def weight_view(ch):
    return WeightView(carried_l=carried_weight_l(ch), bag_l=bag_weight_l(ch),
                      ignore_bag_weight=ch.ignore_bag_weight, load=load_status(ch))


def bases(ch):
    """(light, maximum) in balks an effect puts in the place of the two base numbers (package 87C G6), None = the usual."""
    from wp.model import sheet_targets as stg
    return tuple(max((int(v) for _s, v, _n in stg.entries(ch, t)), default=None) if stg._has(ch, t) else None for t in ("load_light", "load_most"))


def shift(ch):
    from wp.model import sheet_targets as stg
    return dv.ability_mod(ch, "str") + stg.value(ch, "load_mod")


def load_status(ch):
    return cdv.load_status(carried_weight_l(ch), shift(ch), *bases(ch))


def overloaded(ch):
    return load_status(ch) == cdv.LOAD_OVER


def heavy_load(ch):
    """Package 61 (owner 2026-12-10, gear.md "Weight"): above the light threshold (the load, up to the maximum, and
    above it): Dex + dodge at most +2, speed -10 ft, the armor check penalty worse by 2."""
    return load_status(ch) != cdv.LOAD_LIGHT
