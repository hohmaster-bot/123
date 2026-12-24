"""Package 52: where an item is, the unload (Razgruzka), the tower part of the base, the item requirements.
Computed on read (D6); nothing here is stored.

- place(it): hands / doll / pouch / base / bag, or ready = unarmed combat (package 69); an immaterial item is always at
  the base (items.immaterial, package 70). An item at the base is not carried (Item.carried False); the unload is carried (Item.pouch, it weighs like the bag: RULES/gear.md "Belt (unload)", Q384).
- pouch_view(ch): (used L, capacity L, over): capacity = the constant items.pouch_capacity_l ("Base 10 L") + the
  effects "pouch_capacity" (gear.md: "buffs or injuries can add bonus belt slots"); over is a warning, never a block.
- tower_view(ch): (used, max): the base slots of the items tagged "tower" lying at the base (tagged_base_slots) of the
  class number "tower_slots" (the class ability data, RULES/classes.md Q339: 0 / 4 / 6); the tower slots are part of
  the base slots ("Vy vse eshche mozhete ispol'zovat' eti sloty bazy kak obychnye").
- requirement_marks(ch, it): (requirements not ticked, qualification missing) for the warnings. Package 55 (owner,
  Q385): the item field "Kvalifikaciya" is the qualification LEVEL this item needs (Item.qualification_n, gear.md /
  training.md: 50 x N, bought per level for THIS item); missing = the level bought is below it (warn, never block).
"""
from wp.core import decimals as dc
from wp.model import items as itm
from wp.model import mastery as mst
from wp.model import sheet_numbers as sn
from wp.model import sheet_targets as stg
from wp.rules_data import rules as rd

HANDS, DOLL, POUCH, BASE, BAG = "hands", "doll", "pouch", "base", "bag"
READY = "ready"                        # package 69: the unarmed combat card and its copies: always ready, in no bag
FOOD = "food"                          # the load detail line of the food (it lies in the bag)
PLACES = (BAG, POUCH, BASE)            # the places move_item puts an item into (the doll / hands: equip commands)
TOWER_TAG = "tower"                    # the tag of a tower base item (shipped tower items, the base item form)
TOWER_SLOTS = "tower_slots"            # the class number of the tower slots (class ability data)
POUCH_TARGET = "pouch_capacity"        # effect target: more unload capacity (L)


def place(it):
    if itm.unarmed(it):
        return READY
    if itm.in_hand(it):
        return HANDS
    if itm.on_doll(it):
        return DOLL
    if itm.at_base(it):
        return BASE
    return POUCH if it.pouch else BAG


def pouch_items(ch):
    return [it for it in ch.items if place(it) == POUCH]


def pouch_capacity(ch):
    return max(0, rd.const("items.pouch_capacity_l", ch) + stg.value(ch, POUCH_TARGET))


def pouch_view(ch):
    used = dc.tidy(sum(itm.weight_l(it) for it in pouch_items(ch)))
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


def requirement_marks(ch, it):
    """(unticked, missing): requirements written and "I meet the conditions" not ticked; the qualification level the
    item needs (qualification_n) not bought yet for this item. Warnings only (owner: never block use)."""
    unticked = bool(it.requirements.strip()) and not it.requirements_met
    missing = int(it.qualification_n) > 0 and itm.qualification_level(it) < int(it.qualification_n)
    return unticked, missing


def view(ch):
    """{"places": {iid: place}, "marks": {iid: (unticked, missing)}, "met": {iid: ticked}, "pouch": (used, cap, over),
    "base": (used, max, over), "tower": (used, max, over)}."""
    return {"places": {it.iid: place(it) for it in ch.items},
            "immaterial": frozenset(it.iid for it in ch.items if itm.immaterial(it)),
            "tower_bonus": frozenset(it.iid for it in ch.items if TOWER_TAG in it.tags and itm.immaterial(it)),
            "charges": {it.iid: itm.counter_of(it) for it in ch.items},
            "auto_delete": frozenset(it.iid for it in ch.items if it.delete_when_empty),
            "weights": {it.iid: dc.tidy(itm.weight_l(it)) for it in ch.items},
            "spent": frozenset(it.iid for it in ch.items if itm.spent(it)),
            "slots": {it.iid: itm.slot_of(it) for it in ch.items},
            "expendable": frozenset(it.iid for it in ch.items if itm.expendable(it)),
            "money": ch.coins, "food": (ch.food_count, ch.food_weight_l),
            "bag_dropped": bool(ch.ignore_bag_weight),
            "marks": {it.iid: requirement_marks(ch, it) for it in ch.items},
            "met": {it.iid: it.requirements_met for it in ch.items},     # the checkbox (set_requirements_met)
            "use": frozenset(it.iid for it in ch.items if mst.can_be_named(it) and len(mst.ways(ch, it)) > 1),   # package 78
            "pouch": pouch_view(ch), "base": sn.base_view(ch), "tower": tower_view(ch)}
