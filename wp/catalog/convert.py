"""Catalog entry -> sheet record (package 18): items and statuses (weapons, armor, feats, skills have their own modules).
Fields kept only in the catalog (no sheet field): items ignore_bag_weight (a character flag). ilvl -> Item.ilvl (Q133)."""
from wp.core import natural as na
from wp.core import rerolls as rr
from wp.core import resource_types as rt
from wp.core.damage import Pool
from wp.core.effects import Effect, OneShot, Status
from wp.model.character import Item
from wp.model.items import BASE_KIND

ITEM_FIELDS = ("kind", "hands", "slot", "weight_l", "quantity", "consumable", "activation_day", "activation_decade",
               "on_use_status", "qualification_n", "base_slot_cost", "hp", "durability", "ilvl", "base_buff",
               "text", "requirements",      # package 52: the description and requirements
               "aftermath", "aftermath_ask",  # package 56: the status applied after the use / the end
               "aftermath_rule", "aftermath_n")   # package 57: its duration rule


def effect(d):
    return Effect(**{k: tuple(v) if isinstance(v, (list, tuple)) else v for k, v in dict(d).items()})


def item_from_entry(entry, iid):
    fields = {k: entry[k] for k in ITEM_FIELDS if k in entry}
    if fields.get("kind") == BASE_KIND:            # package 70: the old kind of a base buff = immaterial
        fields.update(kind="", base_buff=True)
    if fields.get("base_buff"):        # package 45 (owner Q330): a base buff is taken straight to the base
        fields["carried"] = False
    if entry.get("tags"):              # package 52: the tag tower of the tower base items (tagged_base_slots)
        fields["tags"] = tuple(str(t) for t in entry["tags"])
    return Item(iid=iid, name=entry["name"], effects_off=tuple(effect(e) for e in entry.get("effects_off", ())),
                effects_on=tuple(effect(e) for e in entry.get("effects_on", ())), source="catalog:" + entry["id"],
                pools=rt.grants_from_data(entry.get("pools")),      # package 68
                natural_attacks=na.from_data(entry.get("natural_attacks")),
                on_use=one_shots(entry.get("on_use")), damage_parts=damage_parts(entry.get("damage_parts")),    # package 73
                rerolls=rr.from_data(entry.get("rerolls")), **fields)


def status_from_entry(entry, sid=""):
    n = int(entry.get("charges_max", 0))
    return Status(entry["name"], sid=sid, effects=tuple(effect(e) for e in entry.get("effects", ())),
                  duration=entry.get("duration", "infinite"), full_ticks=int(entry.get("full_ticks", 0)),
                  charges=Pool(n, n) if n else None, charge_source=entry.get("charge_source", "own"),
                  charge_per_round=int(entry.get("charge_per_round", 0)),
                  cooldown_rounds=int(entry.get("cooldown_rounds", 0)), per_tick_hp=int(entry.get("per_tick_hp", 0)),
                  per_tick_dice=str(entry.get("per_tick_dice", "")),
                  temp_hp_stacks=bool(entry.get("temp_hp_stacks", False)),
                  ignores_iterative=bool(entry.get("ignores_iterative", False)), active=False,
                  refresh_on_reuse=bool(entry.get("refresh_on_reuse", False)),
                  tags=tuple(str(t) for t in entry.get("tags", ())), rerolls=rr.from_data(entry.get("rerolls")),
                  pools=rt.grants_from_data(entry.get("pools")),
                  natural_attacks=na.from_data(entry.get("natural_attacks")),
                  source="catalog:" + entry["id"], one_shot=one_shots(entry.get("one_shot")),
                  note=str(entry.get("text") or entry.get("description") or ""),
                  **{k: entry[k] for k in STATUS_EXTRA if k in entry})


STATUS_EXTRA = ("kind", "escape_dc", "aftermath", "aftermath_ask",    # package 56: the status window fields
                "aftermath_rule", "aftermath_n", "own_source",   # package 57: the aftermath duration, own source
                "duration_text", "nominal_rounds",   # package 58: the spell duration text, until ended by the rule
                "source_kind",         # package 72: the source kind (class, basic, spell ...)
                "keep_on_long_rest")   # package 63 (Q444 changed): a round status that stays through the long rest


def one_shots(rows):
    """Package 56: the one-time part of a catalog status ([{"resource": "temp_hp", "amount": 2}]): OneShot records."""
    return tuple(OneShot(str(o["resource"]), int(o.get("amount", 0)), str(o.get("dice", ""))) for o in (rows or ()))


def damage_parts(rows):
    """Package 73: the extra parts of the weapon damage ([{"dice_count": "1", "die_size": 6, "damage_type": "fire"}])."""
    from wp.model.class_types import SpellDamage
    return tuple(SpellDamage(**{k: str(v) if k in ("dice_count", "flat") else v for k, v in dict(d).items()})
                 for d in (rows or ()))


def one_shot_rows(records):
    """The same back: a catalog row keeps `dice` only when there is one (package 73)."""
    return [dict({"resource": o.resource, "amount": o.amount}, **({"dice": o.dice} if o.dice else {})) for o in records]


ENTRY_SKIP = ("sid", "source", "active", "remaining", "rounds_lasted", "temp_hp_left", "stacks", "cooldown_current",
              "hidden", "favorite", "held_by", "held_kept")    # the state of one character, not of a catalog entry


def _plain(v):
    if isinstance(v, (tuple, list)):
        return [_plain(x) for x in v]
    if isinstance(v, dict):
        return {k: _plain(x) for k, x in v.items()}
    return v


def entry_from_status(st, own_source=""):
    """Package 57 (owner Q405): a sheet status as a status catalog entry (the fields that differ from the defaults;
    the state of the character - on / off, rounds left, rounds lasted - is not copied). own_source names the
    player's own source of the status window (the entry lives in the user catalog, shared by all characters)."""
    from dataclasses import fields as dc_fields
    out = {"name": st.name}
    defaults = Status("x")
    for f in dc_fields(Status):
        k = f.name
        if k in ENTRY_SKIP or k in ("name", "effects", "one_shot", "charges", "note", "triggers", "rerolls",
                                    "pools", "natural_attacks", "per_tick_restore", "tags"):
            continue
        v = getattr(st, k)
        if v != getattr(defaults, k):
            out[k] = _plain(v)
    if st.effects:
        out["effects"] = [{k: _plain(v) for k, v in e.__dict__.items() if v != getattr(Effect(e.target), k)
                           or k == "target"} for e in st.effects]
    if st.one_shot:
        out["one_shot"] = one_shot_rows(st.one_shot)
    if st.charges is not None:
        out["charges_max"] = st.charges.max
    if st.pools:                       # package 68
        out["pools"] = rt.grants_to_data(st.pools)
    if st.natural_attacks:             # package 76
        out["natural_attacks"] = na.to_data(st.natural_attacks)
    if st.tags:
        out["tags"] = list(st.tags)
    if st.note:
        out["text"] = st.note
    out["own_source"] = own_source or st.own_source
    return out
