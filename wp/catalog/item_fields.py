"""Package 78 (owner: "vstavit' v katalog tekst i on sozdayot ... predmet"): the fields of an item as a catalog
entry stores them, both ways. Every field of Item travels except STATE (what one character did with his copy:
worn, held, current charges and HP, activated, bought qualification, the place of it, the source label).
The entry keys are the Item field names; a card of armor says some of them under its own names (ac_bonus ...).
decode() raises ValueError / TypeError on a wrong shape."""
import dataclasses

from wp.catalog import technique_rows
from wp.core import dice as dc
from wp.core import natural as na
from wp.core import rerolls as rr
from wp.core import resource_types as rt
from wp.core.effects import Effect, OneShot
from wp.core.triggers import Trigger
from wp.model.character import Item, Usage
from wp.model.class_types import QualificationAbility, SpellDamage

STATE = ("iid", "equipped", "in_hands", "hand", "carried", "activated", "unloaded", "active_until", "qualified",
         "qualification_bought", "hp_current", "destroyed", "requirements_met", "worn_slot", "pouch", "source")
CARRIED = tuple(f.name for f in dataclasses.fields(Item) if f.name not in STATE and f.name != "name")
TEXT_LISTS = ("groups", "tags", "variable")


def effect(d):
    """Queue task 40: a die in the value is no number: "1d10 + level", or {"dice": "1d10", "plus": "level", "max_plus": 10} of the
    data = the dice and the formula of the rest (Effect.dice, value)."""
    d = dict(d)
    if isinstance(d.get("value"), dict):
        v = d["value"]
        plus = v.get("plus", 0)
        d.update(dice=str(v["dice"]), value="min(%s, %s)" % (v["max_plus"], plus) if "max_plus" in v else plus)
    elif isinstance(d.get("value"), str) and not d.get("dice"):
        d["dice"], d["value"] = dc.split(d["value"])
    return Effect(**{k: tuple(v) if isinstance(v, (list, tuple)) else v for k, v in dict(d).items()})


def one_shots(rows):
    """Package 56: the one-time part of a catalog status ([{"resource": "temp_hp", "amount": 2}]): OneShot records."""
    return tuple(OneShot(str(o["resource"]), int(o.get("amount", 0)), str(o.get("dice", ""))) for o in (rows or ()))


def damage_parts(rows):
    """Package 73: the extra parts of the weapon damage ([{"dice_count": "1", "die_size": 6, "damage_type": "fire"}])."""
    return tuple(SpellDamage(**{k: str(v) if k in ("dice_count", "flat", "times") else v for k, v in dict(d).items()})
                 for d in (rows or ()))


def one_shot_rows(records):
    """The same back: a catalog row keeps `dice` only when there is one (package 73)."""
    return [dict({"resource": o.resource, "amount": o.amount}, **({"dice": o.dice} if o.dice else {})) for o in records]


def _triggers(rows):
    return tuple(Trigger(**dict(d, tid=str(d.get("tid") or "trigger_%d" % (i + 1)), params=dict(d.get("params") or {})))
                 for i, d in enumerate(rows or ()))


def _abilities(rows):
    return tuple(QualificationAbility(str(d.get("aid") or "ability_%d" % (i + 1)), str(d.get("text", "")),
                                      tuple(effect(e) for e in d.get("effects", ())), int(d.get("level", 1)))
                 for i, d in enumerate(rows or ()))


def _usage(d):
    """{"charges": N, "recharge": rule, "cooldown_rounds": K} -> a full Usage (None = no charges and no cooldown)."""
    if not d:
        return None
    n = int(d.get("charges", 0))
    return Usage(charges_max=n, charges_current=n, recharge=str(d.get("recharge", "manual")),
                 cooldown_rounds=int(d.get("cooldown_rounds", 0)))


def _text_list(rows):
    if isinstance(rows, str):
        raise ValueError("a list expected")
    return tuple(str(x) for x in (rows or ()))


DECODE = {"effects_off": lambda v: tuple(effect(d) for d in (v or ())),
          "effects_on": lambda v: tuple(effect(d) for d in (v or ())),
          "on_use": one_shots, "damage_parts": damage_parts, "throws": damage_parts, "pools": rt.grants_from_data,
          "natural_attacks": na.from_data, "rerolls": rr.from_data, "triggers": _triggers,
          "qualification_abilities": _abilities, "usage": _usage, "maneuvers": lambda v: technique_rows.records(v)}


def decode(name, value):
    """The entry value of a field -> the value of the Item field."""
    if name in TEXT_LISTS:
        return _text_list(value)
    return DECODE[name](value) if name in DECODE else value


def _plain(v):
    if isinstance(v, (tuple, list)):
        return [_plain(x) for x in v]
    if isinstance(v, dict):
        return {k: _plain(x) for k, x in v.items()}
    if dataclasses.is_dataclass(v):
        return _row(v)
    return v


def _row(rec, keep=()):
    """A record as a dict: the keys that differ from the defaults (+ keep, the ids)."""
    out = {}
    for f in dataclasses.fields(rec):
        v = getattr(rec, f.name)
        default = (f.default if f.default is not dataclasses.MISSING
                   else f.default_factory() if f.default_factory is not dataclasses.MISSING else dataclasses.MISSING)
        if f.name in keep or default is dataclasses.MISSING or v != default:
            out[f.name] = _plain(v)
    return out


ENCODE = {"effects_off": lambda v: [_row(e) for e in v], "effects_on": lambda v: [_row(e) for e in v],
          "on_use": one_shot_rows, "damage_parts": lambda v: [_row(p) for p in v],
          "throws": lambda v: [_row(p) for p in v], "pools": rt.grants_to_data,
          "natural_attacks": na.to_data, "maneuvers": lambda v: [technique_rows.row(m) for m in v],
          "rerolls": lambda v: [{"id": r.rrid, "name": r.name, "charges": r.charges_max, "recharge": r.recharge}
                                for r in v],
          "triggers": lambda v: [_row(t, keep=("tid",)) for t in v],
          "qualification_abilities": lambda v: [_row(a, keep=("aid",)) for a in v],
          "usage": lambda u: None if u is None else {"charges": u.charges_max, "recharge": u.recharge,
                                                     "cooldown_rounds": u.cooldown_rounds}}


def encode(name, value):
    return ENCODE[name](value) if name in ENCODE else _plain(value)


def comparable(name, value):
    """The value of a field without the state inside it (what is left of the charges)."""
    if name == "usage":
        return None if value is None else (value.charges_max, value.recharge, value.cooldown_rounds)
    if name == "rerolls":
        return tuple((r.rrid, r.name, r.charges_max, r.recharge) for r in value)
    return value


def override(item, entry, skip=()):
    """The item with every field the entry names itself (skip: names a card says in its own way)."""
    return dataclasses.replace(item, **{k: decode(k, entry[k]) for k in CARRIED if k in entry and k not in skip})


def same(a, b):
    """The names of the carried fields in which two items differ (the state is not looked at)."""
    return tuple(k for k in ("name",) + CARRIED if comparable(k, getattr(a, k)) != comparable(k, getattr(b, k)))
