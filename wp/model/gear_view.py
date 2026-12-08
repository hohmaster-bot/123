"""Package 52: where an item is, the unload (Razgruzka), the tower part of the base, the item requirements.
Computed on read (D6); nothing here is stored.

- place(it): hands / doll / pouch / base / bag (one of PLACES). An item at the base is not carried (Item.carried
  False); the unload is carried (Item.pouch, it weighs like the bag: RULES/gear.md "Belt (unload)", Q384).
- pouch_view(ch): (used L, capacity L, over): capacity = the constant items.pouch_capacity_l ("Base 10 L") + the
  effects "pouch_capacity" (gear.md: "buffs or injuries can add bonus belt slots"); over is a warning, never a block.
- tower_view(ch): (used, max): the base slots of the items tagged "tower" lying at the base (tagged_base_slots) of the
  class number "tower_slots" (the class ability data, RULES/classes.md Q339: 0 / 4 / 6); the tower slots are part of
  the base slots ("Vy vse eshche mozhete ispol'zovat' eti sloty bazy kak obychnye").
- owned_qualifications(ch): the names (lower case) of the catalog trainings the character has (units > 0) and of the
  abilities he owns; requirement_marks(ch, it): (requirements not ticked, qualification missing) for the warnings.
"""
from wp.model import items as itm
from wp.model import sheet_numbers as sn
from wp.model import sheet_targets as stg
from wp.rules_data import rules as rd

HANDS, DOLL, POUCH, BASE, BAG = "hands", "doll", "pouch", "base", "bag"
PLACES = (BAG, POUCH, BASE)            # the places move_item puts an item into (the doll / hands: equip commands)
TOWER_TAG = "tower"                    # the tag of a tower base item (shipped tower items, the base item form)
TOWER_SLOTS = "tower_slots"            # the class number of the tower slots (class ability data)
POUCH_TARGET = "pouch_capacity"        # effect target: more unload capacity (L)


def place(it):
    if it.in_hands:
        return HANDS
    if it.equipped:
        return DOLL
    if not it.carried:
        return BASE
    return POUCH if it.pouch else BAG


def pouch_items(ch):
    return [it for it in ch.items if place(it) == POUCH]


def pouch_capacity(ch):
    return max(0, rd.const("items.pouch_capacity_l", ch) + stg.value(ch, POUCH_TARGET))


def pouch_view(ch):
    used = sum(itm.weight_l(it) for it in pouch_items(ch))
    cap = pouch_capacity(ch)
    return used, cap, used > cap


def tower_max(ch):
    from wp.model import class_view
    return max([int(v) for _f, nid, _n, v, _fo, _no in class_view.numbers(ch) if nid == TOWER_SLOTS] or [0])


def tower_used(ch):
    from wp.model import formula_vars as fv
    return fv.tagged_base_slots(ch, TOWER_TAG)


def tower_view(ch):
    used, mx = tower_used(ch), tower_max(ch)
    return used, mx, used > mx


def owned_qualifications(ch):
    names = {t.name.strip().lower() for t in ch.trainings if t.units > 0}
    names |= {(f.title or f.fid).strip().lower() for f in ch.feats}
    return names


def requirement_marks(ch, it, owned=None):
    """(unticked, missing): requirements written and "I meet the conditions" not ticked; a qualification named that
    the character does not own. Warnings only (owner: never block use)."""
    unticked = bool(it.requirements.strip()) and not it.requirements_met
    q = it.needs_qualification.strip().lower()
    missing = bool(q) and q not in (owned if owned is not None else owned_qualifications(ch))
    return unticked, missing


def view(ch):
    """{"places": {iid: place}, "marks": {iid: (unticked, missing)}, "met": {iid: ticked}, "pouch": (used, cap, over),
    "base": (used, max, over), "tower": (used, max, over)}."""
    owned = owned_qualifications(ch)
    return {"places": {it.iid: place(it) for it in ch.items},
            "marks": {it.iid: requirement_marks(ch, it, owned) for it in ch.items},
            "met": {it.iid: it.requirements_met for it in ch.items},     # the checkbox (set_requirements_met)
            "pouch": pouch_view(ch), "base": sn.base_view(ch), "tower": tower_view(ch)}
