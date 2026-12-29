"""Queue task 60 B (Q673; RULES/gear.md "The common shop"): a thing sold for 20 % and repaired for 10 % of its price. Numbers by hand.
Run: python Wp_claude/tests/model/test_p98f_shop.py"""
import os
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import gear_data as gd  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.commands.base import CommandError  # noqa: E402
from wp.model import items as itm  # noqa: E402
from wp.model.character import Character, Item, Usage  # noqa: E402

S = Suite("test_p98f_shop")
TMP = tempfile.mkdtemp(prefix="wp_p98f_shop_")
SWORD = Item(iid="sword", name="Sword", price_sp=15, hp=10, hp_current=4, quantity=1)


def hero(*items, coins=10):
    ch = Character()
    return replace(ch, items=ch.items + tuple(items), coins=coins)


def reason(ch, command, **params):
    try:
        dispatch(ch, command, **params)
    except CommandError as e:
        return e.reason
    return ""


@S.case("sell", "price 15: 20 % = 3; 10 + 3 = 13 and the thing is gone; the sum 4 typed: 14", (13, False, 14))
def _():
    a = dispatch(hero(SWORD), "sell_item", iid="sword", price=15).state
    return a.coins, any(i.iid == "sword" for i in a.items), dispatch(hero(SWORD), "sell_item", iid="sword", amount=4).state.coins


@S.case("repair", "price 15: 10 % = 1.5; 10 - 1.5 = 8.5; 4 of 10 HP -> 10; with 1 of money: -0.5 and a warning, not refused", (8.5, 10, -0.5, True))
def _():
    a = dispatch(hero(SWORD), "repair_item", iid="sword", price=15).state
    b = dispatch(hero(SWORD, coins=1), "repair_item", iid="sword", price=15)
    return a.coins, itm.hp_current(a.item("sword")), b.state.coins, "money_negative" in b.info["warnings"]


@S.case("refused", "nobody knows the price; a whole thing and a destroyed one are not repaired; the fists are not sold; a sum below 0",
        ("sum_needed", "item_whole", "item_destroyed", "not_for_sale", "out_of_range"))
def _():
    ch = hero(SWORD)
    whole, gone = hero(replace(SWORD, hp_current=10)), hero(replace(SWORD, hp_current=-1, destroyed=True))
    fists = replace(SWORD, iid=itm.UNARMED, wkind=itm.UNARMED_KIND)
    return (reason(ch, "sell_item", iid="sword"), reason(whole, "repair_item", iid="sword", price=15), reason(gone, "repair_item", iid="sword", price=15),
            reason(replace(ch, items=(fists,)), "sell_item", iid=itm.UNARMED, price=1), reason(ch, "sell_item", iid="sword", amount=-1))


def session(kind, eid):
    folder = tempfile.mkdtemp(dir=TMP)
    s = Session(os.path.join(folder, "characters"), os.path.join(folder, "settings"))
    s.new_player("hero")
    assert s.dispatch("catalog_add", **ui_data.take_params(s, kind, eid)).ok
    return s, s.character.items[-1]


@S.case("worth", "leather armor 20 (its card says 20 pr.): sold for 4, whole = no repair; bolts, a pack of 10 for 0.1: 10 give 0.02, 5 give 0.01; an own thing: nobody knows",
        ({"sell": 4}, {"sell": 0.02}, {"sell": 0.01}, {"sell": None}))
def _():
    s, armor = session("armor_shields", "leather_armor")
    b, bolts = session("weapons", "bolts")
    return gd.trade(s, armor), gd.trade(b, bolts), gd.trade(b, replace(bolts, quantity=5)), gd.trade(s, Item(iid="own", name="Own", source="own"))


@S.case("charges", "a thing with charges is asked about", (True, False))
def _():
    return gd.has_charges(replace(SWORD, usage=Usage(3, 3, "manual"))), gd.has_charges(SWORD)


if __name__ == "__main__":
    sys.exit(S.run())
