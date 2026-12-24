"""Package 79 part 0.3 (owner Q524): the mastery picks "weapon HP +1" and "durability" of the way a weapon is USED WITH
NOW work while it is in the hands, with or without an attack record; another way or not in the hands = no bonus. The
stored HP stays when the weapon is taken off: the present HP is only limited by the maximum.
Run: python Wp_claude/tests/model/test_pkg79a.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from test_pkg8 import SW_REC, hero, mastery, run, sword  # noqa: E402

from wp.core.weapons import Weapon  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model.character import SHIELD, AttackRecord, Item, WeaponEntry  # noqa: E402

S = Suite("test_pkg79a")

PICKS = ("parry_1", "attack_1", "crit_1", "hp_1")         # blades at 12: the pick "weapon HP +1"
TWO_WAYS = mastery(*PICKS) + (WeaponEntry(Weapon("saws", grades=4)),)


def view(ch, iid="sw"):
    v = dv.item_view(ch, iid)
    return v.hp_current, v.hp_max


def off(ch, iid="sw"):
    return run(ch, ("move_item", {"iid": iid, "place": "bag"}))


def on(ch):
    return run(ch, ("equip_hands", {"iid": "sw"}))


S.case("no-record", "in the hands without any record: base 11 + the HP pick of the automatic way = 12", (12, 12))(
    lambda: view(hero(items=(sword(hp=11),), weapons=mastery(*PICKS))))
S.case("record", "the same with a record of that way", (12, 12))(
    lambda: view(hero(items=(sword(hp=11),), attacks=(SW_REC,), weapons=mastery(*PICKS))))
S.case("auto-way", "two ways, no record: the one with the highest level (blades 12) gives its pick", (12, 12))(
    lambda: view(hero(items=(sword(hp=11, groups=("saws", "blades")),), weapons=TWO_WAYS)))
S.case("other-way", "used with the other way (saws): 11", (11, 11))(
    lambda: view(hero(items=(sword(hp=11, groups=("blades", "saws")),),
                      attacks=(AttackRecord("r", "sw", "saws"),), weapons=TWO_WAYS)))
S.case("chosen-way", "the player chooses saws -> 11, back to automatic -> 12", ((11, 11), (12, 12)))(
    lambda: (lambda c: (view(run(c, ("set_weapon_use", {"iid": "sw", "way": "saws"}))),
                        view(run(c, ("set_weapon_use", {"iid": "sw", "way": "saws"}),
                                 ("set_weapon_use", {"iid": "sw", "way": ""})))))(
        hero(items=(sword(hp=11, groups=("blades", "saws")),), weapons=TWO_WAYS)))
S.case("off", "not in the hands: the maximum is 11, the shown HP 11", (11, 11))(
    lambda: view(off(hero(items=(sword(hp=11),), weapons=mastery(*PICKS)))))


@S.case("off-on", "off 11/11, on again 12/12: taking off neither damages nor heals", ((11, 11), (12, 12)))
def _():
    c = off(hero(items=(sword(hp=11),), weapons=mastery(*PICKS)))
    return view(c), view(on(c))


@S.case("notches", "4 damage (8 of 12), off: 8 of 11, on: 8 of 12 - the notches stay", ((8, 12), (8, 11), (8, 12)))
def _():
    c = run(hero(items=(sword(hp=11),), weapons=mastery(*PICKS)), ("damage_item", {"iid": "sw", "amount": 4}))
    d = off(c)
    return view(c), view(d), view(on(d))


@S.case("20-times", "20 times off and on: nothing drifts", (((12, 12), (12, 12)), ((8, 12), (8, 12))))
def _():
    out = []
    for damage in (0, 4):
        c = hero(items=(sword(hp=11),), weapons=mastery(*PICKS))
        if damage:
            c = run(c, ("damage_item", {"iid": "sw", "amount": damage}))
        first = view(c)
        for _n in range(20):
            c = on(off(c))
        out.append((first, view(c)))
    return tuple(out)


@S.case("activation-off-hand", "a +3 sword taken off and switched off keeps what the pick gave: back in the hands it is whole",
        ((14, 14), (12, 12)))
def _():
    c = hero(items=(sword(hp=11, enchant=3, activation_day=1),), weapons=mastery(*PICKS))
    c = run(c, ("activate_item", {"iid": "sw"}), ("set_item_hp", {"iid": "sw", "value": 15}))
    c = off(c)
    held = view(c)
    return held, view(on(run(c, ("deactivate_item", {"iid": "sw"}))))


@S.case("activation-small", "the same where the rounding shows it: hp 4, +5: off the hands 9/9, switched off and back 5/5",
        ((9, 9), (5, 5)))
def _():
    c = hero(items=(sword(hp=4, enchant=5, activation_day=1),), weapons=mastery(*PICKS))
    c = run(c, ("activate_item", {"iid": "sw"}), ("set_item_hp", {"iid": "sw", "value": 10}))
    c = off(c)
    held = view(c)
    return held, view(on(run(c, ("deactivate_item", {"iid": "sw"}))))


@S.case("shield", "package 84 0.9(a): a record of a group the shield does not have counts as the automatic way (Contact), "
        "which has no HP pick here", ((11, 11), (11, 11)))
def _():
    shield = Item("sh", "shield", kind=SHIELD, hands=1, in_hands=True, shield=1, hp=11)
    c = hero(items=(shield,), attacks=(AttackRecord("r", "sh", "blades"),), weapons=mastery(*PICKS))
    return view(c, "sh"), view(off(c, "sh"), "sh")


if __name__ == "__main__":
    sys.exit(S.run())
