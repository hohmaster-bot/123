"""Package 69 (owner 2026-12-16): the item tabs, money, food. EXPECTED by hand from RULES/items_tabs.md:
- Q482 (final): an item without a slot is a base item: it lies at the base, gives its bonuses there, is never worn or
  moved to the bag; any other item at the base is only stored;
- at the base only the base slots count, elsewhere only the weight; the food adds pieces x the weight of one piece;
- charges -1 / +1 / set; at 0 the item stays unless "delete when it runs out" is on (one undo step);
- a catalog purchase takes the money price; below 0 = a warning; Q487: the data of an item never disappears.
Run: python Wp_claude/tests/model/test_pkg69a.py"""
import io
import json
import os
import shutil
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app.session import Session  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.commands.base import CommandError  # noqa: E402
from wp.core.effects import Effect  # noqa: E402
from wp.core.resource_types import PoolGrant  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import gear_view as gv  # noqa: E402
from wp.model import items as itm  # noqa: E402
from wp.model import money  # noqa: E402
from wp.model import pool_view as pv  # noqa: E402
from wp.model.character import Character, Item, Usage  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_pkg69a")
CHARS = os.path.join(HERE, "..", "characters")
TMP = tempfile.mkdtemp(prefix="wp_p69a_")
AC1 = (Effect("ac", 1, "deflection"),)


def arrows(n=20, **kw):
    return Item("arrows", "Arrows", usage=Usage(charges_max=20, charges_current=n, recharge="manual"), weight_l=3,
                pouch=True, **kw)


def hero(*items, **kw):
    return Character(items=items, **kw)


def run(ch, cmd, **kw):
    return dispatch(ch, cmd, **kw)


def why(ch, cmd, **kw):
    try:
        dispatch(ch, cmd, **kw)
    except CommandError as e:
        return e.reason
    return ""


def shipped(kind, eid):
    return next(e for e in cs.load_shipped(kind).entries if e["id"] == eid)


# ---------------------------------------------------------------- Q482: the slot decides
def ac(ch):
    s = Session(os.path.join(TMP, "v"), os.path.join(TMP, "vs"))
    s.character = ch
    return s.view("defense")["modes"]["front"]


@S.case("no-slot-base", "Q482: a ring without a slot lies at the base and gives +1 AC there; refused to wear, to the hands, "
        "onto the doll, into the bag and the unload",
        ("base", 11, ["base_buff_not_equipment"] * 3, ["base_item_stays"] * 2))
def _():
    ch = hero(Item("r", "Ring", effects_off=AC1))
    return (gv.place(ch.item("r")), ac(ch),
            [why(ch, "equip_item", iid="r"), why(ch, "equip_hands", iid="r"), why(ch, "equip_to_slot", iid="r", slot="fingers")],
            [why(ch, "move_item", iid="r", place=p) for p in ("bag", "pouch")])


@S.case("no-slot-old-file", "Q482: an old file says the ring without a slot is worn: it is at the base all the same, the doll "
        "does not show it", ("base", False))
def _():
    it = Item("r", "Ring", equipped=True, effects_off=AC1)
    return gv.place(it), itm.on_doll(it)


@S.case("slot-ring", "Q482: the same ring with the slot fingers: the bag gives nothing (10), worn +1 (11), at the base nothing",
        (("bag", 10), ("doll", 11), ("base", 10)))
def _():
    ch = hero(Item("r", "Ring", slot="fingers", effects_off=AC1))
    worn = run(ch, "equip_item", iid="r").state
    base = run(worn, "move_item", iid="r", place="base").state
    return tuple((gv.place(c.item("r")), ac(c)) for c in (ch, worn, base))


@S.case("derived-slots", "items_tabs.md: a weapon and a shield go to the hands, an armor to the armor slot, arrows and a potion to "
        "the unload; a plain thing has no slot", ["hands", "hands", "armor", "belt_pouch", "belt_pouch", ""])
def _():
    return [itm.slot_of(i) for i in (Item("a", "a", kind="weapon"), Item("b", "b", shield=1), Item("c", "c", armor=4),
                                     arrows(), Item("e", "e", consumable=True), Item("f", "f"))]


@S.case("new-items-at-base", "Q482: the short form without a slot puts the thing at the base with a warning; with a slot into the "
        "bag; made for the unload it is a consumable",
        (("base", ["base_item_at_base"]), ("bag", []), ("pouch", [])))
def _():
    out = []
    for kw in ({}, {"slot": "belt"}, {"place": "pouch", "charges": 3}):
        r = run(hero(), "add_own_item", name="X", **kw)
        out.append((gv.place(r.state.items[-1]), list(r.info["warnings"])))
    return tuple(out)


# ---------------------------------------------------------------- D: weight or base slots
@S.case("weight-or-slots", "part D: a chest 100 L with 2 base slots: in the bag load 100 and base 0; at the base load 0 and base 2; "
        "back again", ((100, 0), (0, 2), (100, 0)))
def _():
    ch = hero(Item("chest", "Chest", slot="back", weight_l=100, base_slot_cost=2))
    there = run(ch, "move_item", iid="chest", place="base").state
    back = run(there, "move_item", iid="chest", place="bag").state
    return tuple((dv.carried_weight_l(c), gv.view(c)["base"][0]) for c in (ch, there, back))


@S.case("stored-gives-nothing", "part D: an axe with the effect AC +1 at the base gives nothing, a base item beside it does; both take "
        "a slot", (11, 2))
def _():
    ch = hero(Item("axe", "Axe", kind="weapon", hands=1, carried=False, effects_off=AC1), Item("lab", "Lab", effects_off=AC1))
    return ac(ch), gv.view(ch)["base"][0]


@S.case("base-over", "part D: 6 slots on 5: a warning, not a block", (True, 6, True))
def _():
    r = run(hero(Item("big", "Big", slot="back", base_slot_cost=6)), "move_item", iid="big", place="base")
    used, _most, over = gv.view(r.state)["base"]
    return "base_over" in r.info["warnings"], used, over


# ---------------------------------------------------------------- B: charges
@S.case("charges", "part B: arrows 20: -1 -> 19, set 5, +1 -> 6; 21 and below 0 refused", (19, 5, 6, "charges_must_0", "not_enough_charges_have"))
def _():
    ch = hero(arrows())
    a = run(ch, "change_item_charges", iid="arrows", delta=-1).state
    b = run(a, "set_item_charges", iid="arrows", value=5).state
    c = run(b, "change_item_charges", iid="arrows", delta=1).state
    return tuple(itm.charges_of(x.item("arrows"))[0] for x in (a, b, c)) + (
        why(ch, "change_item_charges", iid="arrows", delta=1), why(hero(arrows(0)), "change_item_charges", iid="arrows", delta=-1))


@S.case("zero-stays", "part B: the last arrow: the item stays, spent, weighs 0 (both by -1 and by Use)", [(True, 0, 0)] * 2)
def _():
    out = []
    for cmd in ("change_item_charges", "use_consumable"):
        ch = run(hero(arrows(1)), cmd, iid="arrows").state
        it = ch.item("arrows")
        out.append((itm.spent(it), itm.weight_l(it), itm.charges_of(it)[0]))
    return out


@S.case("use-cooldown", "gear.md Charges and cooldown: Use of a wand 3 / 3 with a cooldown of 2 rounds: 2 / 3 and 2 rounds to wait; the second "
        "Use is refused", (2, 2, "cooldown_rounds_left"))
def _():
    wand = Item("w", "Wand", consumable=True, usage=Usage(charges_max=3, charges_current=3, recharge="manual", cooldown_rounds=2), pouch=True)
    ch = run(hero(wand), "use_consumable", iid="w").state
    u = ch.item("w").usage
    return u.charges_current, u.cooldown_current, why(ch, "use_consumable", iid="w")


def session(ch, tag):
    s = Session(os.path.join(TMP, tag, "c"), os.path.join(TMP, tag, "s"))
    s.new("Hero", ch)
    return s


@S.case("zero-deletes", "part B: with the checkbox the item is gone at 0, its name is in the result; ONE undo brings back the item with "
        "its charge; a pile of potions the same way",
        ((), ("Arrows",), [("arrows", 1)], ()))
def _():
    s = session(hero(arrows(1)), "del")
    s.dispatch("set_delete_when_empty", iid="arrows", on=True)
    r = s.dispatch("change_item_charges", iid="arrows", delta=-1)
    gone = s.character.items
    s.undo()
    back = [(i.iid, itm.charges_of(i)[0]) for i in s.character.items]
    one = hero(Item("p", "Potion", consumable=True, quantity=1, pouch=True, delete_when_empty=True))
    return gone, r.info["deleted"], back, run(one, "use_consumable", iid="p").state.items


@S.case("zero-default-off", "part B: the checkbox is off by default", False)
def _():
    return Item("x", "x").delete_when_empty


@S.case("no-charges", "part B: a thing without charges has nothing to count", ("item_no_charges", "item_no_charges"))
def _():
    ch = hero(Item("axe", "Axe", kind="weapon", hands=1))
    return why(ch, "change_item_charges", iid="axe", delta=1), why(ch, "set_delete_when_empty", iid="axe", on=True)


# ---------------------------------------------------------------- A: money and food
@S.case("food-load", "part A: 6 pieces of 2 L: load 0 -> 12; the bag dropped -> 0; -1 refused", (0, 12, 0, "out_of_range"))
def _():
    ch = hero()
    fed = run(ch, "set_food", count=6, weight_l=2).state
    down = run(fed, "set_ignore_bag_weight", value=True).state
    return dv.carried_weight_l(ch), dv.carried_weight_l(fed), dv.carried_weight_l(down), why(ch, "set_food", count=-1)


@S.case("money-typed", "items_tabs.md Money: 12,5 gold = 125 silver, shown 12.5; -3 gold is stored with a warning",
        (125, "12.5", None, (-30, ["money_negative"])))
def _():
    r = run(hero(), "set_money", value=money.parse("-3"))
    return money.parse("12,5"), money.text(125), money.parse("abc"), (r.state.money, r.info["warnings"])


@S.case("money-purchase", "part A: 25 gold, a dagger for 10 silver = 1 gold -> 24 (240 silver), no training spent; with 0 gold -> "
        "-1 gold and the warning; Add takes it for free",
        ((240, 50, "dagger"), (-10, ["money_negative"]), 250))
def _():
    e = shipped("weapons", "dagger")
    rich = hero(money=250, training=50)
    r = run(rich, "catalog_buy", kind="weapons", entry=e)
    poor = run(hero(), "catalog_buy", kind="weapons", entry=e)
    free = run(rich, "catalog_add", kind="weapons", entry=e).state
    return ((r.state.money, r.state.training, r.state.items[-1].wkind), (poor.state.money, poor.info["warnings"]), free.money)


@S.case("money-no-price", "part A: an improvised weapon has no price: Buy is refused, Add works", ("no_money_price", 1))
def _():
    e = shipped("weapons", "improvised")
    return why(hero(money=99), "catalog_buy", kind="weapons", entry=e), len(run(hero(), "catalog_add", kind="weapons", entry=e).state.items)


@S.case("money-prices", "items_tabs.md Money: 3 gp = 30 silver, 5 sp = 5; '15 pr.' is an unknown money (Q489)", [30, 5, None, 7, None])
def _():
    return [money.price_of({"p": v}, "p") for v in ("3 gp", "5 sp", "15 pr.", 7, "")]


# ---------------------------------------------------------------- Q487: nothing is lost
@S.case("data-kept", "Q487: charges 3 of 5, HP 4 of 6, the resource 1 of 2, the typed name and the own slot survive: put on (its own "
        "and another slot), taken off, to the base, back to the bag", [("Wand", 3, 4, 1, "neck")] * 6)
def _():
    it = Item("w", "Wand", slot="neck", usage=Usage(charges_max=5, charges_current=3, recharge="long_rest"), hp=6, hp_current=4,
              durability=5, pools=(PoolGrant("spark", "Spark", max=2),))
    ch = run(hero(), "add_entry", collection="items", record=it).state
    pid = ch.pools[0].pid
    ch = run(ch, "spend_pool", pid=pid, n=1).state
    out = []
    for cmd, kw in (("equip_item", {}), ("unequip_item", {}), ("equip_to_slot", {"slot": "head"}), ("unequip_slot", {"slot": "head"}),
                    ("move_item", {"place": "base"}), ("move_item", {"place": "bag"})):
        ch = run(ch, cmd, **(kw if cmd == "unequip_slot" else dict(kw, iid=ch.items[0].iid))).state
        i, p = ch.items[0], ch.pools[0]
        out.append((i.name, i.usage.charges_current, i.hp_current, pv.current(ch, p), i.slot))
    return out


@S.case("worn-elsewhere", "Q487: a hat on the neck: worn_slot neck, its own slot head; taken off: worn_slot empty", (("neck", "head"), ("", "head")))
def _():
    ch = run(hero(Item("hat", "Hat", slot="head")), "equip_to_slot", iid="hat", slot="neck").state
    off = run(ch, "unequip_slot", slot="neck").state
    return tuple((c.item("hat").worn_slot, c.item("hat").slot) for c in (ch, off))


# ---------------------------------------------------------------- C: unarmed combat
def fists():
    return run(hero(), "copy_unarmed", name="Fists").state


@S.case("unarmed-copy", "part C: the copy stands beside the base card, both always ready; the copy is removed, the base one is not; "
        "no bag, no base, no slot for it", ("ready", "Fists", "own", "", "unarmed_stays", ["unarmed_stays"] * 3))
def _():
    start = Item("unarmed", "Unarmed", kind="weapon", wkind="unarmed_combat")
    ch = run(hero(start), "copy_unarmed", name="Fists").state
    copy = ch.items[-1]
    return (gv.place(copy), copy.name, copy.source, why(ch, "remove_item", iid=copy.iid), why(ch, "remove_item", iid="unarmed"),
            [why(ch, "move_item", iid="unarmed", place="base"), why(ch, "equip_item", iid="unarmed"),
             why(ch, "equip_to_slot", iid=copy.iid, slot="head")])


# ---------------------------------------------------------------- saves
def opened(name):
    path = os.path.join(CHARS, name)
    before = io.open(path, "rb").read()
    s = Session(os.path.join(TMP, name, "c"), os.path.join(TMP, name, "s"))
    os.makedirs(s.characters_dir)
    shutil.copy(path, os.path.join(s.characters_dir, "hero.json"))
    ch = s.open("hero")
    return ch, cio.loads(cio.dumps(ch)), before == io.open(os.path.join(s.characters_dir, "hero.json"), "rb").read()


@S.case("old-saves", "the old and the current save of Clementine open, keep every item and every field after a save, the file on disk is "
        "untouched; money 0, no food; the things without a slot (the stick, the book, the components) are base items",
        [(4, True, True, (0, 0, 0), ["ready", "base", "base", "base"])] * 2)
def _():
    out = []
    for name in ("clementine_before_68.json", "clementine.json"):
        ch, again, same = opened(name)
        out.append((len(ch.items), again.items == ch.items, same, (ch.money, ch.food_count, ch.food_weight_l),
                    [gv.place(i) for i in ch.items]))
    return out


@S.case("new-fields-saved", "the new numbers live in the file: money, food, the checkbox, the chosen slot",
        (-5, 6, 2, True, "neck"))
def _():
    ch = hero(arrows(delete_when_empty=True), Item("hat", "Hat", slot="head", equipped=True, worn_slot="neck"), money=-5,
              food_count=6, food_weight_l=2)
    path = os.path.join(TMP, "x.json")
    cio.save(ch, path)
    json.loads(io.open(path, encoding="utf-8").read())
    c = cio.load(path)
    return c.money, c.food_count, c.food_weight_l, c.item("arrows").delete_when_empty, c.item("hat").worn_slot


if __name__ == "__main__":
    code = S.run()
    shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(code)
