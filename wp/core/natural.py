"""Natural attacks (package 76 D, RULES/combat.md "Natural attacks"): claws, a bite, a tail, horns ... A carrier lists what it
gives (Feat / Item / Status.natural_attacks); wp/model/natural.py makes the attack rows of it. Frozen data, no logic."""
import dataclasses
from dataclasses import dataclass


@dataclass(frozen=True)
class NaturalAttack:
    nid: str                           # id inside its carrier (from the data or made by the program)
    name: str = ""                     # "" = the name of the carrier
    dice: str = ""                     # the damage dice ("1d8"), the same for every size
    damage_type: str = ""              # a damage type id; "" = not said
    extra: str = ""                    # one more part of the damage ("1d6", "2"), shown, never summed
    extra_type: str = ""
    stat: str = ""                     # the attack stat; "" = the default of a melee attack (Str)
    crit_range: int = 20              # like the card of a weapon (Item)
    crit_mult: int = 2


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
