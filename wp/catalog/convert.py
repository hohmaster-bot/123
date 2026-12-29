"""Catalog entry <-> sheet record (package 18): items and statuses (feats, skills have their own modules).
Fields kept only in the catalog (no sheet field): items ignore_bag_weight (a character flag). ilvl -> Item.ilvl (Q133).
An item is an entry of one of three kinds (package 78): weapons, armor_shields, items; entry_to_item is what "take"
does, entry_from_item is its mirror (every field of the item except the state, wp/catalog/item_fields.py)."""
from dataclasses import replace

from wp.catalog import item_fields as itf
from wp.catalog.item_fields import damage_parts, effect, one_shot_rows, one_shots  # noqa: F401 (their home moved)
from wp.core import natural as na
from wp.core import rerolls as rr
from wp.core import resource_types as rt
from wp.core.damage import Pool
from wp.core.effects import Effect, Status
from wp.model.character import SHIELD, WEAPON, Item
from wp.model.items import BASE_KIND

ITEM_KINDS = ("items", "weapons", "armor_shields")    # the catalog kinds that become an item


def item_from_entry(entry, iid):
    fields = {k: itf.decode(k, entry[k]) for k in itf.CARRIED if k in entry}
    if fields.get("kind") == BASE_KIND:            # package 70: the old kind of a base buff = immaterial
        fields.update(kind="", base_buff=True)
    if fields.get("base_buff"):        # package 45 (owner Q330): a base buff is taken straight to the base
        fields["carried"] = False
    return Item(iid=iid, name=entry["name"], source="catalog:" + entry["id"], **fields)


def default_levels():
    """{word: level} of the shipped weapons catalog."""
    from wp.catalog import store as cs
    from wp.catalog import weapons_catalog as wcat
    return wcat.qualification_levels(cs.Layers(cs.load_shipped("weapons"), None))


def entry_to_item(kind, entry, iid, levels=None):
    """The item an entry of one of ITEM_KINDS gives; KeyError / ValueError / TypeError on a broken entry."""
    if kind == "weapons":
        from wp.catalog import weapons_catalog as wcat
        cat = wcat.from_entries((), [entry], dict(levels) if levels else default_levels())
        return replace(wcat.make_item(cat, entry["id"], iid), source="catalog:" + entry["id"])
    if kind == "armor_shields":
        from wp.catalog import armor_catalog as acat
        return replace(acat.make_item(acat._row(entry), iid), source="catalog:" + entry["id"])
    return item_from_entry(entry, iid)


def item_entry_kind(item):
    """weapons (has groups, or is a weapon), armor_shields (what the card of armor can say), else items."""
    from wp.catalog import armor_catalog as acat
    if item.groups or item.kind == WEAPON:
        return "weapons"
    if item.skill_penalty > 0:
        return "items"
    if item.kind == SHIELD and item.shield_type in acat.CATEGORIES[acat.SHIELD]:
        return "items" if item.armor or item.armor_type or item.touch_bonus else acat.KIND
    if not item.kind and item.armor_type in acat.CATEGORIES[acat.ARMOR]:
        return "items" if item.shield or item.shield_type else acat.KIND
    return "items"


def _armor_card(it):
    shield = it.kind == SHIELD
    card = {"kind": "shield" if shield else "armor", "category": it.shield_type if shield else it.armor_type,
            "ac_bonus": it.shield if shield else it.armor, "max_dex": it.max_dex, "skill_penalty": -it.skill_penalty,
            "speed_penalty_ft": it.speed_penalty_ft, "spell_penalty_mana": it.spell_penalty_mana,
            "spell_failure_pct": it.spell_failure_pct, "hardness": it.durability, "hp": it.hp, "weight": it.weight_l}
    if it.durable is not None:
        card["durable"] = it.durable
    if not shield:
        card["touch_bonus"] = it.touch_bonus
    return card


def entry_from_item(item, levels=None):
    """(catalog kind, entry without an id) of a sheet item: the card of its kind, then every field in which the
    item a "take" of that card gives still differs. levels: {qualification word: level} of the weapons catalog."""
    levels = dict(levels) if levels else default_levels()
    kind = item_entry_kind(item)
    entry = {"name": item.name}
    if kind == "armor_shields":
        entry.update(_armor_card(item))
    elif kind == "weapons" and item.qualification in levels:
        entry["qualification"] = item.qualification
    base = entry_to_item(kind, dict(entry, id="x"), "x", levels)
    for k in itf.same(base, item):
        entry[k] = itf.encode(k, getattr(item, k))
    entry.pop("org", None)             # package 84: the id of this character; a code names the catalog entry instead
    return kind, entry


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
                "attacks",             # package 83 D5: ends after so many attacks
    "attack_group", "this_round",   # package 84
    "one_roll",                    # package 95R
    "tone",                        # package 100: good / bad / neutral
    "ends_on_move", "iterative_limit", "strike",   # package 87A
    "keep_on_long_rest")   # package 63 (Q444 changed): a round status that stays through the long rest


ENTRY_SKIP = ("sid", "source", "active", "remaining", "rounds_lasted", "temp_hp_left", "stacks", "cooldown_current",
              "attacks_used", "hidden", "favorite", "held_by", "held_kept")    # the state of one character, not of a catalog entry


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
