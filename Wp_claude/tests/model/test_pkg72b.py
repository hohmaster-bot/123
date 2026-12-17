"""Package 72 E (owner 2026-12-17, RULES/gear.md "Weight", items_tabs.md "Money"). Numbers by hand:
- the weight takes decimals: 14 arrows of 0.15 = 2.1; 3 x 0.1 = 0.3 (no 0.30000000000000004); a load of 59 is light, 59.1
  is heavy (Str 10: limits 59 / 109); food 5 x 0.1 = 0.5; the unload 10: 10 is full, 10.1 is over;
- the weapons cost 1 / 10 of the old silver: dagger 1, stiletto and spiked gauntlet 0.5, staff 0.2, crossbow 1, bolts
  0.1; the armor keeps its prices; 1 - 0.1 x 3 = 0.7 of money;
- the stick of Clementine = the club: 1d4 / 1d6, 20 / x2, B, the basic group, weight 10, one hand.
Run: python Wp_claude/tests/model/test_pkg72b.py"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
from _runner import ROOT, Suite  # noqa: E402

from wp.catalog import store as cs  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.core import decimals as dc  # noqa: E402
from wp.model import gear_view as gv  # noqa: E402
from wp.model import load_view as lv  # noqa: E402
from wp.model import money  # noqa: E402
from wp.model.character import Character, Item  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_pkg72b")
WEAPONS = {e["id"]: e for e in cs.load_shipped("weapons").entries}


def bag(*rows, **kw):
    return Character(items=tuple(Item(iid="i%d" % i, name="x", weight_l=w, quantity=n) for i, (w, n) in enumerate(rows)), **kw)


S.case("e-sum", "0.15 x 14 = 2.1; 0.1 three times = 0.3; 1/3 x 3 = 1", (2.1, 0.3, 1))(
    lambda: (lv.carried_weight_l(bag((0.15, 14))), lv.carried_weight_l(bag((0.1, 1), (0.1, 1), (0.1, 1))),
             lv.carried_weight_l(bag((1 / 3, 3)))))
S.case("e-limit", "gear.md, Str 10: 59 is light, 59.1 heavy, 109.1 over", ("light", "heavy", "overload"))(
    lambda: tuple(lv.load_status(bag(*rows)) for rows in (((59, 1),), ((59, 1), (0.1, 1)), ((109, 1), (0.1, 1)))))
S.case("e-food", "5 pieces of 0.1 = 0.5 of load", 0.5)(
    lambda: lv.carried_weight_l(dispatch(Character(), "set_food", count=5, weight_l=0.1).state))


def _pouch():
    out = []
    for w in (1, 1.01):
        ch = dispatch(Character(), "add_own_item", name="potion", place="pouch", weight_l=w, quantity=10).state
        out.append(gv.pouch_view(ch))
    return out


S.case("e-pouch", "the unload of 10: 10 x 1 is full, 10 x 1.01 = 10.1 is over", [(10, 10, False), (10.1, 10, True)])(_pouch)


def _kept():
    ch = dispatch(Character(), "add_own_item", name="arrow", weight_l=0.15, quantity=20).state
    again = cio.loads(cio.dumps(ch))
    return again.items[0].weight_l, lv.carried_weight_l(again), again == ch


S.case("e-kept", "the exact weight is stored and read back: 0.15, twenty of them 3", (0.15, 3, True))(_kept)
S.case("e-typed", "0,15 and 0.15 are the same; 12 stays whole; words are no number", (0.15, 0.15, 12, None, -3))(
    lambda: tuple(dc.parse(x) for x in ("0,15", "0.15", "12", "a1", "\u22123")))


S.case("e-prices", "the silver prices / 10; the club is free as before", {
    "dagger": 1, "stiletto": 0.5, "spiked_gauntlet": 0.5, "quarterstaff": 0.2, "light_crossbow": 1, "bolts": 0.1, "club": 0})(
    lambda: {k: money.price_of(WEAPONS[k], "price_sp") for k in ("dagger", "stiletto", "spiked_gauntlet", "quarterstaff",
                                                                "light_crossbow", "bolts", "club")})


def _buy():
    ch = dispatch(Character(), "set_money", value=1).state
    for _ in range(3):
        ch = dispatch(ch, "catalog_buy", kind="weapons", entry=WEAPONS["bolts"]).state
    return ch.coins, dispatch(ch, "set_money", value=money.parse("12,5")).state.coins


S.case("e-money", "1 - three packs of bolts for 0.1 = 0.7 exactly; 12,5 can be typed", (0.7, 12.5))(_buy)


def _stick():
    ch = cio.load(os.path.join(HERE, "..", "characters", "clementine.json"))
    it = next(i for i in ch.items if i.name == "\u041f\u0430\u043b\u043a\u0430")
    return (it.damage_small, it.damage_medium, it.crit_range, it.crit_mult, it.dmg_type, it.groups, it.weight_l, it.hands,
            lv.carried_weight_l(ch))


S.case("e-stick", "Q494: the stick of Clementine has the damage, the group and the weight of the club; the load 10",
       ("1d4", "1d6", 20, 2, "B", ("basic_simple",), 10, 1, 10))(_stick)


def _labels():
    """No litre is left in the texts; the weight texts say b (ru "\\u0431")."""
    with open(os.path.join(ROOT, "wp", "i18n", "ru.json"), encoding="utf-8") as f:
        ru = json.load(f)
    keys = ("form.field.weight_l", "catalog.field.weight_l", "tabs_page.col.weight", "gear.pouch_counter", "gear.quick.unit",
            "gear.food_total", "sources.load.carried", "tip.load_item", "effect_target.pouch_capacity", "journal.cmd.set_food")
    bad = [k for k in keys if " \u0431" not in " " + ru[k]]
    litres = [k for k, v in ru.items() if any(x in " " + v + " " for x in (" L ", " L)", " L,", ", L ", "\u043b\u0438\u0442\u0440", ", \u041b ", "} \u043b "))]
    return bad, litres


S.case("e-label", "the unit is the balk, shown b, everywhere; no litre is left", ([], []))(_labels)

if __name__ == "__main__":
    sys.exit(S.run())
