"""Package 87B B-1.13: the double attack. The weapon one begins with is the first one (all of the Str, the penalty of the main
hand), the other the second; one light weapon of the two is enough; the hands play no part. The independent count below is
written from the owner's words, not taken from wp/model/twf.py. Then the double weapon, both-hands presses, paired
techniques. Run: python Wp_claude/tests/model/test_p87b_twf.py"""
import itertools
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.catalog import weapons_catalog as wc  # noqa: E402
from wp.commands import CommandError, dispatch  # noqa: E402
from wp.core.effects import Effect, Status  # noqa: E402
from wp.core.weapons import Weapon  # noqa: E402
from wp.model import maneuver_view as mv  # noqa: E402
from wp.model import twf  # noqa: E402
from wp.model.character import (Ability, AttackRecord, Character, Feat, Item, Maneuver, Special,  # noqa: E402
                                WeaponEntry)

S = Suite("test_p87b_twf")
CAT = wc.load_default()
FEAT = Feat("two_weapon_fighting", flags=(twf.TWF_FLAG,))
LIGHT = {"sword": False, "axe": False, "dagger": True, "knife": True}


def weapon(kind, hand, iid="", **more):
    return Item(iid or kind + hand, kind, kind="weapon", hands=1, in_hands=True, hand=hand, wkind=kind, finesse=LIGHT[kind],
                groups=("blades",), damage_medium="1d6", damage_small="1d4", **more)


def hero(items, strength=18, feat=False, less=0, **more):
    a = dict(Character().abilities)
    a["str"] = Ability(strength)
    st = (Status("less", effects=(Effect(twf.REDUCTION, less),)),) if less else ()
    return Character(abilities=a, items=tuple(items), feats=(FEAT,) if feat else (), statuses=st, **more)


def rid(ch, iid):
    from wp.model import records as rec
    return next(r.rid for r in rec.visible(ch) if r.item == iid)


def pair(ch, iid):
    c = twf.combination(twf.toggled(ch, rid(ch, iid)), rid(ch, iid))
    return (c.main_penalty, c.off_penalty), (c.main.to_hit, c.off.to_hit), (c.main.damage, c.off.damage), c


def by_hand(first, second, strength, feat, less):
    """The owner's words: -6 / -10; one light: 2 less each; the feat: 2 and 6 less; never a bonus. Str: all, half down."""
    a, b = -6, -10
    if LIGHT[first] or LIGHT[second]:
        a, b = a + 2, b + 2
    if feat:
        a, b = a + 2, b + 6
    a, b = min(0, a + less), min(0, b + less)
    mod = (strength - 10) // 2
    half = mod // 2 if mod > 0 else mod
    return (a, b), (mod + a, mod + b), (mod, half)


@S.case("all pairs", "every pair, both hands, begun with each, feat, reduction, Str 3-22: against the independent count", (5120, []))
def _():
    n, bad = 0, []
    for right, left, feat, less, strength in itertools.product(LIGHT, LIGHT, (False, True), (0, 1, 3, 12), range(3, 23)):
        ch = hero((weapon(right, "right"), weapon(left, "left")), strength, feat, less)
        for one, other, side in ((right, left, "right"), (left, right, "left")):
            got = pair(ch, one + side)
            n += 1
            if got[:3] != by_hand(one, other, strength, feat, less):
                bad.append((right, left, one, feat, less, strength, got[:3]))
    return n, bad[:3]


TABLE = {("sword", "axe", "sword"): ((-6, -10), (-4, -4)), ("sword", "axe", "axe"): ((-6, -10), (-4, -4)),
         ("sword", "dagger", "sword"): ((-4, -8), (-2, -2)), ("sword", "dagger", "dagger"): ((-4, -8), (-2, -2)),
         ("dagger", "sword", "dagger"): ((-4, -8), (-2, -2)), ("dagger", "sword", "sword"): ((-4, -8), (-2, -2)),
         ("dagger", "knife", "dagger"): ((-4, -8), (-2, -2)), ("dagger", "knife", "knife"): ((-4, -8), (-2, -2))}
for (_r, _l, _first), _want in TABLE.items():
    for _str, _dmg in ((18, (4, 2)), (11, (0, 0)), (16, (3, 1)), (8, (-1, -1))):
        S.case("%s/%s from %s, Str %d" % (_r, _l, _first, _str), "the table of the package: penalties without / with the feat, Str",
               _want + (_dmg,))(lambda r=_r, l=_l, f=_first, s=_str: tuple(
                   pair(hero((weapon(r, "right"), weapon(l, "left")), s, feat), f + ("right" if f == r else "left"))[0]
                   for feat in (False, True)) + (pair(hero((weapon(r, "right"), weapon(l, "left")), s), f + ("right" if f == r else "left"))[2],))

S.case("reduction", "the reduction of a class: never a bonus", ((-1, -5), (0, 0)))(lambda: tuple(
    pair(hero((weapon("sword", "right"), weapon("axe", "left")), less=n), "swordright")[0] for n in (5, 12)))


@S.case("own numbers", "each weapon keeps its enchantment and its own dice", ((4 - 4 + 1, 4 - 8), ("1d8", "1d6"), (4, 2)))
def _():
    ch = hero((replace(weapon("sword", "right", masterwork=True), damage_medium="1d8"), weapon("dagger", "left")))
    _p, hit, damage, c = pair(ch, "swordright")
    return hit, (c.main.dice[1], c.off.dice[1]), damage


@S.case("staff", "a double weapon: both ends the full Str, the other end the second row, -4 / -8, feat -2 / -2; one attack x1.5",
        ((-4, -8), (-2, -2), (3, 3), ("1d6", "1d4"), 4))
def _():
    from wp.model import attack_view as av
    staff = replace(wc.make_item(CAT, "quarterstaff", "qs"), in_hands=True, damage_medium="1d6", damage_medium2="1d4")
    a = pair(hero((staff,), 16), "qs")
    b = pair(hero((staff,), 16, True), "qs")
    ch = hero((staff,), 16)
    return a[0], b[0], a[2], (a[3].main.dice[1], a[3].off.dice[1]), av.by_record(ch, rid(ch, "qs")).damage


@S.case("fist", "a sword and a fist (chosen by hand): light", ((-4, -8), (4, 2)))
def _():
    ch = hero((weapon("sword", "right"),), attacks=(AttackRecord("s", "swordright", "blades"),
                                                    AttackRecord("u", "unarmed", "unarmed_combat")))
    ch = dispatch(ch, "set_twf", rid="s", off="u").state
    c = twf.combination(ch, "s")
    return (c.main_penalty, c.off_penalty), (c.main.damage, c.off.damage)


def refused(fn):
    try:
        fn()
    except CommandError as e:
        return e.reason
    return "done"


@S.case("no pair", "one weapon, a two-handed one: no double attack", ("two_weapon_combination_needs",) * 2)
def _():
    big = replace(weapon("axe", "right"), hands=2)
    return tuple(refused(lambda c=c, i=i: dispatch(c, "use_attack", rid=rid(c, i), way="double"))
                 for c, i in ((hero((weapon("sword", "right"),)), "swordright"), (hero((big,)), "axeright")))


@S.case("press", "one press = one step of the iteration and one action; the toggle is not touched", (1, 2, False))
def _():
    ch = hero((weapon("sword", "right"), weapon("dagger", "left")), in_combat=True)
    a = dispatch(ch, "use_attack", rid=rid(ch, "daggerleft"), way="double").state
    b = dispatch(a, "use_attack", rid=rid(a, "daggerleft"), way="double").state
    return a.iterative_count, b.iterative_count, any(r.twf for r in b.attacks)


@S.case("second", "the second double attack of the round: the iterative penalty at both, -5", (-5, -5))
def _():
    ch = hero((weapon("sword", "right"), weapon("dagger", "left")), in_combat=True)
    before = pair(ch, "swordright")[1]
    after = pair(dispatch(ch, "use_attack", rid=rid(ch, "swordright"), way="double").state, "swordright")[1]
    return tuple(y - x for x, y in zip(before, after))


# ------------------------------------------------------------------ paired techniques
def style(level, need=0):
    return dict(weapons=(WeaponEntry(Weapon("blades", 3, 1, grades=level, basics=False)),),
                maneuvers=(Maneuver("m", "Pair", required_tags=("blades",), required_group="blades", required_level=need,
                                    special=Special(pair_kinds=("sword", "dagger"), pair_less=2)),))


def tech(ch, feat=False):
    v = mv.view_one(ch, ch.maneuvers[0])
    return v


def pens(ch):
    v = tech(ch)
    e = v.weapons[0]
    return tuple(next((ln.value for ln in x.to_hit_lines if ln.label == "two-weapon"), 0) for x in (e.view, e.second))


SWORDS = (weapon("sword", "right"), weapon("sword", "left"))
S.case("paired", "two swords of no light kind, 2 less: -4 / -8, with the feat -2 / -2", ((-4, -8), (-2, -2)))(
    lambda: (pens(hero(SWORDS, **style(4))), pens(hero(SWORDS, feat=True, **style(4)))))
DAGGERS = (weapon("dagger", "right"), weapon("dagger", "left"))
S.case("paired light", "two light ones, 2 less: -2 / -6, with the feat 0 / 0", ((-2, -6), (0, 0)))(
    lambda: (pens(hero(DAGGERS, **style(4))), pens(hero(DAGGERS, feat=True, **style(4)))))
S.case("paired other", "a sword and a dagger: grey with the reason; the double attack is there as usual",
       (False, ("needs_pair",), (-4, -8)))(
    lambda: (lambda ch: (tech(ch).available, tech(ch).reasons, pair(ch, "swordright")[0]))(
        hero((weapon("sword", "right"), weapon("dagger", "left")), **style(4))))
S.case("paired level", "below the level: grey, says the level", (False, ("group_level_6",)))(
    lambda: (lambda v: (v.available, v.reasons))(tech(hero(SWORDS, **style(2, 6)))))


@S.case("paired one below", "one of the two needs a higher level by itself: grey for both", (False, (7, 7)))
def _():
    v = tech(hero((SWORDS[0], replace(SWORDS[1], required_level=7, qualification_n=7)), **style(4)))
    return v.available, tuple(e.need for e in v.weapons)


@S.case("paired fists", "bare hands, free: 0 / 0, all of the Str and half; with a sword in the hand: grey",
        ((0, 0), (4, 2), (4, 4), False))
def _():
    m = Maneuver("m", "Fists", special=Special(with_what="unarmed", pair_kinds=("unarmed",), pair_free=True))
    full = replace(m, special=replace(m.special, pair_full_str=True))
    a, b = hero((), maneuvers=(m,)), hero((), maneuvers=(full,))
    ea, eb = tech(a).weapons[0], tech(b).weapons[0]
    return (pens(a), (ea.view.damage, ea.second.damage), (eb.view.damage, eb.second.damage),
            tech(hero((weapon("sword", "right"),), maneuvers=(m,))).available)


@S.case("paired press", "one press: one step of the iteration", 1)
def _():
    ch = hero(SWORDS, in_combat=True, **style(4))
    return dispatch(ch, "use_maneuver", mid="m").state.iterative_count


if __name__ == "__main__":
    sys.exit(S.run())
