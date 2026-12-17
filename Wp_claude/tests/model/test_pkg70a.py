"""Package 70 A, B (the owner's correction): EXPECTED by hand from RULES/items_tabs.md:
- an item without a slot is an ordinary thing of the bag: bag <-> base, never worn, gives nothing at the base;
- an immaterial item (the checkbox "Nematerial'nyj" = Item.base_buff): weight 0, always at the base, cannot be taken out
  or worn, the ONLY one that gives bonuses there;
- quantity (arrows, potions): by hand and by Use, at 0 grey, "delete at 0" only here; an immaterial item may have one:
  it stays at the base and gives its bonus while the quantity is above 0;
- charges come back at the chosen moment and at no other; at 0 they never delete anything;
- old files on reading. Run: python Wp_claude/tests/model/test_pkg70a.py"""
import json
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.commands import dispatch  # noqa: E402
from wp.commands.base import CommandError  # noqa: E402
from wp.core.effects import Effect  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import gear_view as gv  # noqa: E402
from wp.model import items as itm  # noqa: E402
from wp.model import usage as us  # noqa: E402
from wp.model.character import Character, Item, Usage  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_pkg70a")
AC1 = (Effect("ac", 1, "deflection"),)
RING = Item("r", "Ring", weight_l=2, effects_off=AC1)                        # no slot: an ordinary thing
LAB = Item("lab", "Lab", base_buff=True, weight_l=7, effects_off=AC1)        # immaterial


def hero(*items, **kw):
    return Character(items=items, **kw)


def run(ch, *steps):
    for cmd, kw in steps:
        ch = dispatch(ch, cmd, **kw).state
    return ch


def why(ch, cmd, **kw):
    try:
        dispatch(ch, cmd, **kw)
    except CommandError as e:
        return e.reason
    return ""


def seen(ch, iid):
    return gv.place(ch.item(iid)), dv.ac(ch)


# ---------------------------------------------------------------- A: an ordinary thing, an immaterial thing
@S.case("slotless", "an ordinary ring without a slot: the bag (AC 10, load 2) -> the base (AC 10, load 0, 1 base slot) -> the bag",
        (("bag", 10, 2, 0), ("base", 10, 0, 1), ("bag", 10, 2, 0)))
def _():
    a = hero(RING)
    b = run(a, ("move_item", dict(iid="r", place="base")))
    c = run(b, ("move_item", dict(iid="r", place="bag")))
    return tuple(seen(x, "r") + (dv.carried_weight_l(x), gv.view(x)["base"][0]) for x in (a, b, c))


@S.case("slotless-worn", "it cannot be worn, not even by an old file that says so (AC 10, in the bag)",
        (["item_without_slot"] * 3, ("bag", 10)))
def _():
    ch = hero(RING)
    return ([why(ch, "equip_item", iid="r"), why(ch, "equip_hands", iid="r"), why(ch, "equip_to_slot", iid="r", slot="fingers")],
            seen(hero(replace(RING, equipped=True)), "r"))


@S.case("immaterial", "an immaterial item: at the base whatever its fields say, weight 0 (of the thing and of the load), +1 AC, takes 1 slot; not to the bag, not to "
        "the unload, not worn", (("base", 11, 0, 0, 1), ["base_item_stays"] * 2, ["base_buff_not_equipment"] * 3))
def _():
    ch = hero(LAB)
    return (seen(ch, "lab") + (itm.weight_l(ch.items[0]), dv.carried_weight_l(ch), gv.view(ch)["base"][0]),
            [why(ch, "move_item", iid="lab", place=p) for p in ("bag", "pouch")],
            [why(ch, "equip_item", iid="lab"), why(ch, "equip_hands", iid="lab"), why(ch, "equip_to_slot", iid="lab", slot="fingers")])


@S.case("immaterial-slot", "the checkbox wins over a slot and over the weapon kind: a sword marked immaterial is at the base", ("base", 11))
def _():
    return seen(hero(Item("s", "Sword", kind="weapon", hands=1, slot="hands", in_hands=True, base_buff=True, effects_off=AC1)), "s")


@S.case("new-thing", "the short form: no slot -> the bag; used up -> the unload; immaterial -> the base without weight and slot",
        (("bag", 3, ""), ("pouch", 3, ""), ("base", 0, "")))
def _():
    out = []
    for kw in ({}, {"consumable": True}, {"immaterial": True, "slot": "belt"}):
        it = dispatch(hero(), "add_own_item", name="X", weight_l=3, **kw).state.items[-1]
        out.append((gv.place(it), it.weight_l, it.slot))
    return tuple(out)


# ---------------------------------------------------------------- B: an immaterial item with a quantity
@S.case("finite-bonus", "a base bonus with 2 pieces: 11; Use -> 1: 11; Use -> 0: 10, still at the base, grey; +1 -> 11; set 5; not to "
        "the unload; with the checkbox the last Use deletes it",
        ((2, 11), (1, 11), (0, 10, "base", True), (1, 11), 5, "base_item_stays", ()))
def _():
    a = hero(replace(LAB, consumable=True, quantity=2))
    use = ("use_consumable", dict(iid="lab"))
    b = run(a, use)
    c = run(b, use)
    d = run(c, ("change_item_charges", dict(iid="lab", delta=1)))
    e = run(d, ("set_item_charges", dict(iid="lab", value=5)))
    gone = run(d, ("set_delete_when_empty", dict(iid="lab", on=True)), use)
    num = lambda x: x.item("lab").quantity        # noqa: E731
    return ((num(a), dv.ac(a)), (num(b), dv.ac(b)), (num(c), dv.ac(c), gv.place(c.item("lab")), itm.spent(c.item("lab"))),
            (num(d), dv.ac(d)), num(e), why(a, "move_item", iid="lab", place="pouch"), gone.items)


# ---------------------------------------------------------------- B: charges
def wand(recharge, n=1):
    return Item("w", "Wand", slot="neck", usage=Usage(charges_max=3, charges_current=n, recharge=recharge))


@S.case("charges-zero", "a wand 1 of 3: Use -> 0: it stays, not grey, its weight counts; no 'delete at 0' for charges, also when an old "
        "field says so", (0, False, 4, "item_no_quantity", 1))
def _():
    ch = run(hero(replace(wand("manual"), weight_l=4)), ("use_consumable", dict(iid="w")))
    it = ch.item("w")
    marked = run(hero(replace(wand("manual"), delete_when_empty=True)), ("change_item_charges", dict(iid="w", delta=-1)))
    return (it.usage.charges_current, itm.spent(it), dv.carried_weight_l(ch), why(ch, "set_delete_when_empty", iid="w", on=True),
            len(marked.items))


# rest.md "What is restored when": the long rest also gives the short rest charges; the others only at their own moment
MOMENTS = ("combat_end", "short_rest", "long_rest", "cycle_end")


@S.case("charges-back", "a wand 1 of 3 comes back to 3 only at its own moment (the long rest also gives 'short rest'): rows = combat_end, "
        "short_rest, long_rest, cycle_end, manual; columns = end of combat, short rest, long rest, end of cycle",
        {"combat_end": [3, 1, 1, 1], "short_rest": [1, 3, 3, 1], "long_rest": [1, 1, 3, 1], "cycle_end": [1, 1, 1, 3],
         "manual": [1, 1, 1, 1]})
def _():
    out = {}
    for mode in MOMENTS + ("manual",):
        row = []
        for steps in ((("start_combat", {}), ("end_combat", {})), (("short_rest", {}),), (("long_rest", {}),), (("end_cycle", {}),)):
            row.append(run(hero(wand(mode)), *steps).item("w").usage.charges_current)
        out[mode] = row
    return out


@S.case("moments-shown", "the form offers the owner's five moments and the one the core already had (start of combat)",
        {"combat_end", "short_rest", "long_rest", "cycle_end", "manual", "combat_start"})
def _():
    return set(us.SHOWN)


# ---------------------------------------------------------------- old files
def old_file(money=0, **fields):
    """The item as a file before package 70 stored it: no field coins."""
    raw = json.loads(cio.dumps(hero(Item("x", "X"))))
    ch = raw["character"]
    ch.pop("coins")
    ch["money"] = money
    ch["items"][0].update(fields)
    return cio.loads(json.dumps(raw))


def use(n, mx, recharge="manual"):
    return dict(_t="Usage", charges_max=mx, charges_current=n, recharge=recharge, cooldown_rounds=0, cooldown_current=0)


@S.case("old-buff", "before 69 a base buff = the flag or the kind 'base': immaterial; a plain slotless item is not", (True, True, False))
def _():
    return (itm.immaterial(old_file(base_buff=True).items[0]), itm.immaterial(old_file(kind="base").items[0]),
            itm.immaterial(old_file().items[0]))


@S.case("old-quantity", "arrows of package 69 (14 of 20 charges, 3 L, in the unload) -> 14 pieces of 0.15 (3 / 20, package 72), used up; delete-at-0 is "
        "kept; 2 scrolls of 3 charges, 1 used -> 5", ((14, True, None, 0.15, True), 5))
def _():
    it = old_file(pouch=True, usage=use(14, 20), weight_l=3, delete_when_empty=True).items[0]
    two = old_file(consumable=True, quantity=2, usage=use(2, 3)).items[0]
    return (it.quantity, it.consumable, it.usage, it.weight_l, it.delete_when_empty), two.quantity


@S.case("old-charges", "a wand of package 69 in the unload, its charges come back on a long rest -> charges with that moment; the mark delete-at-0 is dropped",
        (2, 3, "long_rest", False, False))
def _():
    it = old_file(consumable=True, pouch=True, usage=use(2, 3, "long_rest"), delete_when_empty=True).items[0]
    return it.usage.charges_current, it.usage.charges_max, it.usage.recharge, it.delete_when_empty, it.consumable


@S.case("old-money", "125 silver was shown as 12.5 -> 12; a new file keeps its number", (12, 125))
def _():
    return old_file(money=125).coins, cio.loads(cio.dumps(hero(coins=125))).coins


if __name__ == "__main__":
    sys.exit(S.run())
