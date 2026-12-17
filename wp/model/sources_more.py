"""More Sources numbers and details (package 59; split from sources.py by module size). No Qt; nothing stored.

- base_slots(ch) -> (total, rows): RULES/gear.md "Base" and training.md "Base points": the stored slots (start 5 +
  the slots bought), the whole base points of attention option 4 (kept in tenths), every effect "base_slots" by its
  record (the rule set Ranniag +3, a race ability, the class ability Magicheskaya bashnya: 2 x professionalism from the
  2nd), the floor at 0. The total is sheet_numbers.base_slots (the same function the window shows).
- base_detail(ch) -> {"used", "max", "over", "items": ((name, slots, tower), ...), "tower": (used, max, over),
  "professionalism"}: what takes the slots (gear.md "Base contents"), the tower part (classes.md Q339).
- comfort_max(ch) -> (total, rows): resources.md "Comfort": 10 (the rule row, owner 2026-12-10), the stored bonus, every
  effect "comfort_max" by its record.
- load_detail(ch) -> {"carried", "light", "heavy", "category", "str", "items": ((name, L, place), ...), "pouch":
  (used, capacity, over), "bag_dropped", "base_light", "base_heavy", "per_b"}: RULES/gear.md "Weight", "Belt
  (unload)", "Load display": the items that weigh, each with its L and its place, the unload part and the limits.
"""
from wp.model import sources as so
from wp.rules_data import rules as rd


def base_slots(ch):
    from wp.model import sheet_numbers as sn
    points = ch.base_points_tenths // rd.const("training.tenths_per_point", ch)
    rows = [so.stored_row("base_bought", ch.base_slots), so.rule_row("base_points", points, "training.md")]
    rows += so._target_rows(ch, "base_slots", "base_slots")
    total = sn.base_slots(ch)
    return total, so._floor(rows, total)


def base_detail(ch):
    from wp.model import gear_view as gv
    from wp.model import items as itm
    from wp.model import sheet_numbers as sn
    used, mx, over = sn.base_view(ch)
    items = tuple((it.name or it.iid, max(0, it.base_slot_cost), gv.TOWER_TAG in it.tags) for it in ch.items
                  if itm.at_base(it) and not itm.spent(it) and not it.destroyed)
    return {"used": used, "max": mx, "over": over, "items": items, "tower": gv.tower_view(ch),
            "professionalism": int(ch.professionalism)}


def comfort_max(ch):
    from wp.model import derived_view as dv
    from wp.core import training as tr
    rows = [so.rule_row("comfort_level", tr.comfort_max(), "resources.md"),
            so.stored_row("comfort_bonus", ch.comfort_bonus)]
    rows += so._target_rows(ch, "comfort_max", "comfort_max")
    total = dv.comfort_max(ch)
    return total, so._floor(rows, total)


def load_detail(ch):
    from wp.core import decimals as dc
    from wp.model import gear_view as gv
    from wp.model import items as itm
    from wp.model import load_view as lv
    from wp.model import screen_view as scr
    ld = scr.load(ch)
    out = []
    for it in ch.items:
        if itm.at_base(it):
            continue
        place = gv.place(it)
        dropped = ch.ignore_bag_weight and lv.in_bag(it)
        w = dc.tidy(itm.weight_l(it))
        if w:
            out.append((it.name or it.iid, w, "dropped" if dropped else place))
    food = dc.tidy(lv.food_weight_l(ch))
    if food:                           # package 69: the food lies in the bag; "" = the window names it
        out.append(("", food, "dropped" if ch.ignore_bag_weight else gv.FOOD))
    return {"carried": ld["carried_l"], "light": ld["light_max_l"], "heavy": ld["heavy_max_l"],
            "category": ld["category"], "items": tuple(out), "pouch": gv.pouch_view(ch),
            "bag_dropped": bool(ch.ignore_bag_weight), "base_light": rd.const("load.light_max_l", ch),
            "base_heavy": rd.const("load.heavy_max_l", ch), "per_b": rd.const("load.l_per_b", ch)}
