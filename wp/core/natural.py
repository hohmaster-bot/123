"""Natural attacks (package 76 D, RULES/combat.md "Natural attacks"): claws, a bite, a tail, horns ... A carrier lists what it
gives (Feat / Item / Status.natural_attacks); wp/model/natural.py makes the attack rows of it. Frozen data, no logic."""
import dataclasses
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class NaturalAttack:
    nid: str                           # id inside its carrier (from the data or made by the program)
    name: str = ""                     # "" = the name of the carrier
    dice: str = ""                     # the damage dice ("1d8"), the same for every size
    damage_type: str = ""              # a damage type id; "" = not said
    extra: str = ""                    # one more part of the damage ("1d6", "2"), shown, never summed
    extra_type: str = ""
    stat: str = ""                     # the attack stat; "" = the default of the kind (melee: Str)
    crit_range: int = 20              # like the card of a weapon (Item)
    crit_mult: int = 2
    # package 77 (owner: "exactly like a weapon attack"): the other settings of an attack record and of a weapon card
    attack_kind: str = ""              # melee / ranged / thrown; "" = melee
    damage_stat: str = ""              # the stat to damage: a stat id, "none", "" = the default of the kind (melee: Str)
    damage_mult: Optional[float] = None   # the factor of that stat (0.5 / 1 / 1.5 ...); None = the default (melee: 1)
    keen: bool = False                 # doubles crit_range
    finesse: bool = False              # with the Finesse feat: the better of Str / Dex to hit
    iterative_step: Optional[int] = None   # its own penalty of a series; None = the rule of the character
    cost_reactions: int = 0            # spent by use_attack
    cost_actions: int = 0              # shown only
    # package 89B: an attack a device makes with a thing of the character (the extra arms of the Mechanic)
    condition: str = ""                # it is there only while this condition holds (formula_vars.condition)
    with_item: bool = False            # made with the weapon chosen for the ability (Feat.choice): its card, its mastery
    to_hit: int = 0                    # its own number to hit
    cost_balance: int = 0              # spent by use_attack
    per_round: int = 0                 # so many times a round, outside the row of attacks; 0 = an attack like any other


def from_data(rows):
    """The field "natural_attacks" of a catalog entry ([{"id": "tail", "dice": "1d8"}]) -> records."""
    names = {f.name for f in dataclasses.fields(NaturalAttack)}
    out = []
    for i, d in enumerate(rows or ()):
        unknown = set(d) - names - {"id"}
        if unknown:
            raise ValueError("unknown fields of a natural attack: %s" % ", ".join(sorted(unknown)))
        out.append(NaturalAttack(str(d.get("id") or "natural_%d" % (i + 1)), **{k: v for k, v in d.items() if k not in ("id", "nid")}))
    return tuple(out)


def to_data(records):
    """The records as catalog data again: only what differs from the defaults."""
    base = NaturalAttack("")
    return [dict({"id": r.nid}, **{f.name: getattr(r, f.name) for f in dataclasses.fields(r)
                                   if f.name != "nid" and getattr(r, f.name) != getattr(base, f.name)}) for r in records]
