"""The wear at the end of a mission (package 81 A1) and the chance not to lose item HP (package 84 B; RULES/modules.md):
a ticked line of the active organisation or an effect "no_wear_chance_pct"; the largest chance counts, never added. One
d100 for EACH thing that would lose HP: not above the chance = it loses none. The brand is looked at BEFORE the wear."""
from dataclasses import replace

from wp.core import dice
from wp.model import derived_view as dv
from wp.model import items as itm
from wp.model import organisations as og

TARGET = "no_wear_chance_pct"


def chance(ch):
    """(the chance in per cent, the name of the organisation when it gave it, else "")."""
    brand = og.chance(ch)
    own = max([int(b.value) for b in dv.all_bonuses(ch) if b.target == TARGET], default=0)
    if brand and brand >= own:
        return brand, og.active(ch).name
    return max(own, 0), ""


def wear(ch, hp, n):
    """(character, report) after one mission: a thing with charges / a quantity loses n of them INSTEAD of item HP (at 0
    nothing changes); every other thing on the character loses hp item HP unless its roll saves it. The report holds names
    and numbers in flat lists (the journal keeps them as they are)."""
    pct, brand = chance(ch)
    keys = ("worn", "saved", "hp_names", "hp_left", "hp_most", "spent_names", "spent_left", "broke_hp", "broke_empty",
            "roll_names", "roll_values")
    out = {k: [] for k in keys}
    items = []
    for it in ch.items:
        if itm.at_base(it) or it.destroyed:
            items.append(it)
            continue
        out["worn"].append(it.iid)
        c = itm.counter_of(it)
        if c is not None:
            left = max(0, c[0] - n)
            if left != c[0]:
                out["spent_names"].append(it.name)
                out["spent_left"].append(left)
                if left == 0:
                    out["broke_empty"].append(it.name)
                it = itm.with_counter(it, left)
        elif itm.tracked(it):
            picks = dv.picks(ch, it)
            now = itm.hp_current(it, picks)
            left = max(0, now - hp)
            if left != now:
                roll = dice.d100() if pct else 0
                if pct:
                    out["roll_names"].append(it.name)
                    out["roll_values"].append(roll)
                if pct and roll <= pct:
                    out["saved"].append(it.name)
                else:
                    out["hp_names"].append(it.name)
                    out["hp_left"].append(left)
                    out["hp_most"].append(itm.hp_max(it, picks))
                    if left == 0:
                        out["broke_hp"].append(it.name)
                    it = itm.with_hp(it, left)
        items.append(it)
    report = {k: tuple(v) for k, v in out.items()}
    report.update(chance=pct, brand=brand)
    return replace(ch, items=tuple(items)), report
