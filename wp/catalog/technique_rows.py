"""A special attack (Maneuver) as a row of a catalog entry (package 99): the row a feat, a thing or a style keeps, with the names of the
fields of its form (wp/ui/special_fields.py); read back by wp/model/races._maneuver. Only what differs from the defaults is written."""
import dataclasses

from wp.model import effect_form as ef

PLAIN = ("to_hit", "damage", "cost_actions", "cost_balance", "cost_spirit", "cost_reactions", "required_level", "required_group", "tag_mode", "moves",
         "icon", "actions", "counts_attack")


def lean(record):
    """The fields of a record that are not its defaults, as plain data."""
    out = {}
    for f in dataclasses.fields(record):
        v = getattr(record, f.name)
        if f.default is not dataclasses.MISSING and v == f.default or f.default_factory is not dataclasses.MISSING and v == f.default_factory():
            continue
        out[f.name] = _data(v)
    return out


def _data(v):
    if dataclasses.is_dataclass(v):
        return lean(v)
    if isinstance(v, (list, tuple)):
        return [_data(x) for x in v]
    if hasattr(v, "items"):
        return {k: _data(x) for k, x in v.items()}
    return v


def row(m):
    out = {"id": m.mid, "name": m.name}
    base = type(m)("", "")
    out.update({k: getattr(m, k) for k in PLAIN if getattr(m, k) != getattr(base, k)})
    if m.description:
        out["description"] = m.description
    if m.required_tags:
        out["required_tags"] = list(m.required_tags)
    if m.effects:
        out["effects"] = [ef.to_data(e) for e in m.effects]
    if m.usage is not None:
        out.update(charges=m.usage.charges_max, recharge=m.usage.recharge)
        if m.usage.cooldown_rounds:
            out["cooldown"] = m.usage.cooldown_rounds
    if m.special is not None and lean(m.special):
        out["special"] = lean(m.special)
    return out


def records(rows):
    from wp.model import races
    return tuple(races._maneuver("", d, "row") for d in rows or ())
