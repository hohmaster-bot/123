"""The extra parts of the weapon damage (package 73 C, RULES/weapons.md "Damage parts"; the owner: "esli moj mech nanosit
d6 fiz i d6 ogon', to nuzhno imet' vozmozhnost' eto zapisat'. Prosto chto by vidno bylo"). Shown only: nothing is rolled,
summed into the damage or taken from anybody.

Part(dice, flat, dtype, note, source): "1d6 fire" of one source. parts(ch, item, ids) -> every part of an attack:
1. the own parts of the weapon card (Item.damage_parts: the component of a spell damage, package 25 F) while it works;
2. the effects "damage_part:<type>" of every source that acts now (a status, an ability, an enchantment, a ring ...) and
   the dice of their effects on "damage" (the number of such an effect is in the total already: no flat part here).
   An effect of another weapon does not count; an effect bound to a weapon or a group counts for it only.
own_types(item) -> the damage types of the weapon's own dice, in the order of the card ("P/S" -> piercing, slashing).
"""
import re
from typing import NamedTuple

from wp.core import bonuses as bo
from wp.model import blocks as blk
from wp.model import defense_view as dfv
from wp.model import derived_view as dv
from wp.model import natural
from wp.model import records as rec
from wp.model import spell_damage as sd

TARGET = "damage_part:"
LETTERS = {"P": "piercing", "S": "slashing", "B": "bludgeoning"}
_WORDS = re.compile(r"[A-Za-z]+")


class Part(NamedTuple):
    dice: str = ""
    flat: int = 0
    dtype: str = ""                    # a damage type id, "" = not said
    note: str = ""                     # a free word of the source ("holy") when it is not a damage type
    source: str = ""                   # the id of the record


def own_types(item):
    words = _WORDS.findall(item.dmg_type) if item is not None else ()
    out = [LETTERS.get(w.upper(), w.lower()) for w in words]
    return tuple(dict.fromkeys(t for t in out if t in dfv.TYPES))


def of_card(ch, item):
    out = []
    for d in item.damage_parts if item is not None and dv.works(ch, item) else ():
        c = sd.component(d, ch.level)
        n, flat = int(c["dice_count"]), int(c["flat"])
        if n > 0 or flat:
            out.append(Part("%dd%d" % (n, c["die_size"]) if n > 0 else "", flat, c["damage_type"], "", item.iid))
    return out


def _other_weapon(ch, src, item):
    it = next((x for x in ch.items if x.iid == src), None)
    return it is not None and bool(rec.attack_groups(it)) and (item is None or it.iid != item.iid)


def _note_type(note):
    """The free word of a dice effect ("fire") is its type when it names one."""
    word = str(note).strip()
    return (word.lower(), "") if word.lower() in dfv.TYPES else ("", word)


def of_effects(ch, item, ids):
    ctx, out = dv.context(ch), []
    for src, e in blk.active_effects(ch):
        typed = e.target.startswith(TARGET)
        if not (typed or e.target == bo.DAMAGE and e.dice) or not e.applies(ctx):
            continue
        if e.weapon is not None and e.weapon not in ids or e.weapon is None and _other_weapon(ch, src, item):
            continue
        flat = int(e.as_bonus(src, ctx).value) if typed else 0
        dtype, note = (e.target[len(TARGET):], e.note) if typed else _note_type(e.note)
        if e.dice or flat:
            out.append(Part(e.dice, flat, dtype, note, src))
    return out


def of_natural(ch, item):
    """The "Dop. uron" of a natural attack (package 76): typed by hand, from its carrier."""
    return [Part(dice, 0, dtype, "", source) for dice, dtype, source in natural.extra(ch, item.iid if item is not None else "")]


def parts(ch, item, ids=()):
    return tuple(of_card(ch, item) + of_natural(ch, item) + of_effects(ch, item, ids))
