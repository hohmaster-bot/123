"""Queue task 65: the feats that were text only count now. Numbers by hand from the owner's text of each feat and RULES/training.md
"Feats that count". Run: python Wp_claude/tests/model/test_p98g_feats.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import attack_rows as ar  # noqa: E402
from wp.app import roll_read as rr  # noqa: E402
from wp.app import roll_text as rt  # noqa: E402
from wp.app import strikes as st  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.commands.base import CommandError  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import stats_view as stv  # noqa: E402
from wp.model import strike as stk  # noqa: E402
from wp.model.character import AttackRecord, Character, Item  # noqa: E402
from wp.model.maneuver_records import Maneuver, Special  # noqa: E402

S = Suite("test_p98g_feats")
FEATS = {e["id"]: e for e in cs.load_shipped("feats").entries}
HEAVY, LIGHT = FEATS["shield_specialization"]["choice_options"][2], FEATS["shield_specialization"]["choice_options"][1]
BUCKLER = FEATS["shield_specialization"]["choice_options"][0]


class Of:
    def __init__(self, ch):
        self.character = ch


def hero(bab=1, level=None, **stats):
    ch = replace(Character(), bab_override=bab, bab=bab, level=level or max(1, bab), training=100000, in_combat=False)
    return replace(ch, abilities=dict(ch.abilities, **{k: replace(ch.ability(k), base=v) for k, v in stats.items()})) if stats else ch


def buy(ch, *ids):
    for i in ids:
        ch = dispatch(ch, "catalog_buy", kind="feats", entry=FEATS[i]).state
    return ch


def choose(ch, value):
    return dispatch(ch, "set_ability_choice", fid=ch.feats[-1].fid, value=value).state


def sword(iid="w", side="right", **more):
    return Item(**dict(dict(iid=iid, name="W", kind="weapon", groups=("basic_simple",), in_hands=True, hand=side, damage_small="1d6",
                            damage_medium="1d8"), **more))


def armed(ch, grip="one", **more):
    return replace(ch, items=ch.items + (sword(**more),), attacks=(AttackRecord("r", "w", "basic_simple", grip=grip),))


def pair(ch):
    return replace(ch, items=ch.items + (sword(), sword("d", "left", finesse=True)),
                   attacks=(AttackRecord("r", "w", "basic_simple", twf=True, twf_off="o"), AttackRecord("o", "d", "basic_simple")))


def rows(ch, kind="attack"):
    return [r for r in ar.rows(Of(ch)) if r["kind"] == kind]


def row(ch):
    return next(r for r in rows(ch) if r["id"] == "r")


def technique(ch, mid):
    return next(r for r in ar.rows(Of(ch)) if r["id"] == mid)["rows"][0]


def struck(ch):
    """((to hit, damage), ...) of the whole press of the pair."""
    found = ar.rows(Of(ch))
    i = next(n for n, r in enumerate(found) if r["id"] == "r")
    return tuple((r["to_hit"], r["damage"]) for r in [found[i]] + ar.offs(found, i))


TWF = ("two_weapon_fighting", "improved_two_weapon_fighting", "greater_two_weapon_fighting")


@S.case("off hand", "BAB 6, Str 18, sword and a light blade, feat I: 6 + 4 - 2 = 8 and 8, damage 4 and half 2; II: one more at -5 = 3; III: at -10 = -2",
        (((8, 4), (8, 2)), ((8, 4), (8, 2), (3, 2)), ((8, 4), (8, 2), (3, 2), (-2, 2))))
def _():
    return tuple(struck(pair(buy(hero(6, str=18), *TWF[:n]))) for n in (1, 2, 3))


@S.case("off hand once", "in a fight: the second press of the round has -5 and no further strikes of the other hand", ((3, 4), (3, 2)))
def _():
    return struck(replace(pair(buy(hero(6, str=18), *TWF)), in_combat=True, iterative_count=1))


@S.case("double slice", "the other hand with the whole Str +4, in the pair and as a grip of its own (half without the feat: 2)", (4, 4, 2))
def _():
    ch, plain = buy(hero(6, str=18), "two_weapon_fighting", "double_slice"), hero(6, str=18)
    return struck(pair(ch))[1][1], row(armed(ch, "off"))["damage"], row(armed(plain, "off"))["damage"]


@S.case("grip", "Power Attack at BAB 4 with the pair: +4 for the first, +2 for the other hand", (4, 2))
def _():
    ch = pair(buy(hero(4), "two_weapon_fighting", "power_attack"))
    ch = dispatch(ch, "activate_status", sid="power_attack").state
    return tuple(sum(stk.number(s, "flat") for s in stk.chosen(ch, ch, ar.target_of(r))) for r in [row(ch)] + rows(ch, "off"))


@S.case("grip of a pair", "a technique with two weapons of one kind, Power Attack at BAB 4: the first +4, the second is the other hand: +2", (4, 2))
def _():
    ch = dispatch(buy(hero(4), "power_attack"), "activate_status", sid="power_attack").state
    ch = replace(ch, items=ch.items + (sword(wkind="k"), sword("d", "left", wkind="k")),
                 maneuvers=ch.maneuvers + (Maneuver(mid="p", name="P", special=Special(pair_kinds=("any",))),))
    m = next(r for r in ar.rows(Of(ch)) if r["id"] == "p")
    return tuple(sum(stk.number(s, "flat") for s in stk.chosen(ch, ch, ar.target_of(r, "p"))) for r in (m["rows"][0], m["seconds"][0]))


def shielded(ch, held=True, **more):
    card = dict(iid="s", name="Shield", kind="shield", shield=2, shield_type="heavy", in_hands=held, hand="left" if held else "", hp=10)
    return replace(ch, items=ch.items + (Item(**dict(card, **more)),))


@S.case("shield", "a heavy shield +2: focus I: AC +1, I and II: +2; the shield in the bag: nothing; the balance does not grow", (1, 2, 0, 0))
def _():
    base, one, two = hero(), buy(hero(), "shield_focus"), buy(hero(), "shield_focus", "greater_shield_focus")
    more = lambda ch, **k: dv.ac(shielded(ch, **k)) - dv.ac(shielded(base, **k))      # noqa: E731
    return more(one), more(two), more(two, held=False), dv.balance_max(shielded(two)) - dv.balance_max(shielded(base))


@S.case("bash", "a blow with the shield in a fight: its AC 2 is gone for the round; with Improved Shield Bash it stays", (2, 0))
def _():
    def lost(ch):
        ch = replace(shielded(ch), in_combat=True, attacks=(AttackRecord("s", "s", "contact"),))
        return dv.ac(ch) - dv.ac(dispatch(ch, "use_attack", rid="s").state)
    return lost(hero()), lost(buy(hero(), "improved_shield_bash"))


@S.case("shield cmd", "Shield Specialization, heavy: CMD + base 2 + focus 2 = 4, the enchantment 3 is not in it; not chosen 0; a light shield 0; "
        "a buckler is no light shield but its own kind", (4, 4, 0, 0, 0, 3))
def _():
    ch = buy(hero(), "shield_focus", "greater_shield_focus", "shield_specialization")
    more = lambda c, **k: stv.cmd(shielded(c, **k)).total - stv.cmd(shielded(hero(), **k)).total      # noqa: E731
    small = dict(shield=1, shield_type="light")
    little = dict(small, name="My buckler")
    return (more(choose(ch, HEAVY)), more(choose(ch, HEAVY), enchant=3, activated=True, activation_day=1), more(ch), more(choose(ch, HEAVY), **small),
            more(choose(ch, LIGHT), **little), more(choose(ch, BUCKLER), **little))


@S.case("base dice", "a sword 1d8, Fatal Strike I, II, III: 1d8 and once, twice, three times more; a large hero: 2d6 and 2d6, 6d6; it costs 2 actions",
        ("1d8+1d8", "1d8+2d8", "1d8+3d8", "2d6+2d6", "2d6+6d6", 2))
def _():
    from wp.commands.action_cmds import actions_current
    said = lambda ch, i: rt.damage_formula(str, technique(armed(buy(ch, i)), i))      # noqa: E731
    big = replace(hero(), size="large")
    ids = ("vital_strike", "improved_vital_strike", "greater_vital_strike")
    ch = replace(armed(buy(hero(), "vital_strike")), in_combat=True)
    return tuple(said(hero(), i) for i in ids) + (said(big, ids[0]), said(big, ids[2]),
                                                  actions_current(ch) - actions_current(dispatch(ch, "use_maneuver", mid="vital_strike", record="r").state))


@S.case("base dice more", "Devastating Strike: +2, +4, +6 damage; II: +2, +4, +6 to the confirmation; a plain attack has nothing of it; the strike has no -5",
        ((2, 2), (4, 4), (6, 6), (0, 0), True))
def _():
    ids = ("vital_strike", "improved_vital_strike", "greater_vital_strike")
    ch = armed(buy(hero(), "devastating_strike", "improved_devastating_strike", *ids))
    got = [(technique(ch, i)["damage"], rt.confirm_bonus(technique(ch, i))) for i in ids]
    later = replace(ch, in_combat=True, iterative_count=1)
    return tuple(got) + ((row(ch)["damage"], rt.confirm_bonus(row(ch))), technique(later, ids[0])["to_hit"] == row(ch)["to_hit"])


@S.case("confirm", "Critical Focus: +4, a weapon x3: +4 and +4 = 8; the hating crit only while its tick is on: 4 -> 8; the hit and the damage stay", (4, 8, 4, 8, True))
def _():
    ch = buy(hero(), "critical_focus")
    hate = armed(buy(ch, "nenavidyashchiy_krit"))
    lit = dispatch(hate, "activate_status", sid="nenavidyashchiy_krit").state
    same = lambda r: (r["to_hit"], r["damage"], r["crit_range"])      # noqa: E731
    return (rt.confirm_bonus(row(armed(ch))), rt.confirm_bonus(row(armed(ch, crit_mult=3))), rt.confirm_bonus(row(hate)), rt.confirm_bonus(row(lit)),
            same(row(lit)) == same(row(armed(hero()))))


@S.case("confirm text", "the throw that confirms has the 4 with the name of the feat; the line of the attack says +4", (True, True))
def _():
    tr = (lambda k, **p: i18n.t(k, "en", **p))
    r = dict(row(armed(buy(hero(), "critical_focus"))), name="W")
    said = rr.confirm_text(tr, r)
    name = FEATS["critical_focus"]["name"]
    return "+4[%s]" % name in said, "+4" in rt.crit_said(tr, r)


@S.case("range", "Improved Critical for the group: 19-20 -> 17-20, 20 -> 19-20; with keen still 17; not chosen or another group: 19", (17, 19, 17, 19, 19))
def _():
    ch = buy(hero(), "improved_critical")
    mine = lambda c, **k: row(choose(armed(c, **k), "basic_simple"))["crit_range"]      # noqa: E731
    two = armed(ch, crit_range=19)
    two = replace(two, items=two.items + (sword("x", "left", groups=("contact",)),))
    return (mine(ch, crit_range=19), mine(ch, crit_range=20), mine(ch, crit_range=19, keen=True), row(armed(ch, crit_range=19))["crit_range"],
            row(choose(two, "contact"))["crit_range"])


@S.case("range again", "taken again = another group; a group nobody knows is refused", (["improved_critical", "improved_critical_2"], "not_found"))
def _():
    ch = buy(hero(), "improved_critical", "improved_critical")
    try:
        choose(ch, "no_such_group")
    except CommandError as e:
        return [f.fid for f in ch.feats], e.reason


@S.case("heal", "half of Con, at least 1: Con 10: 5 -> 6; Con 18: 5 -> 7; nothing healed stays 0; never above the maximum; a potion too; short rest at "
        "level 1: 2 + 1 + 1 = 4", (6, 7, 0, True, 6, 4))
def _():
    from wp.commands import changes
    hurt = lambda ch: replace(ch, hp_current=-30 + dv.hp_max(ch))      # noqa: E731
    one, big = hurt(buy(hero(), "fast_healer")), hurt(buy(hero(con=18), "fast_healer"))
    got = lambda ch, n: dispatch(ch, "restore", resource="hp", amount=n).state.hp_current - ch.hp_current      # noqa: E731
    full = replace(one, hp_current=dv.hp_max(one) - 1)
    return (got(one, 5), got(big, 5), got(one, 0), dispatch(full, "restore", resource="hp", amount=5).state.hp_current == dv.hp_max(full),
            changes.apply(one, "hp", 5).hp_current - one.hp_current, dispatch(one, "short_rest").state.hp_current - one.hp_current)


@S.case("tough nut", "HP -3 in a fight: a tick takes 2 HP, with the feat 0; stabilized without a warning; one reminder", (-5, -3, (), 1))
def _():
    def fall(ch):
        return dispatch(replace(ch, in_combat=True, hp_current=5), "set_value", resource="hp", value=-3).state
    plain, tough = fall(hero()), fall(buy(hero(), "diehard"))
    calm = dispatch(tough, "set_negative_state", state="stabilized")
    return dispatch(plain, "tick").state.hp_current, dispatch(tough, "tick").state.hp_current, calm.info.get("warnings", ()), len(tough.trigger_notes)


@S.case("cmd", "Defensive Combat Training: level 8, BAB 4: CMD +4; II: +4 more", (4, 8))
def _():
    ch = hero(4, 8)
    one = buy(ch, "defensive_combat_training")
    return stv.cmd(one).total - stv.cmd(ch).total, stv.cmd(buy(one, "zashchitnaya_boevaya_podgotovka_ii")).total - stv.cmd(ch).total


@S.case("lance", "the charge on a mount: 1d8 x2, with a lance x3", ("(1d8)*2", "(1d8)*3"))
def _():
    lance = FEATS["spirited_charge"]["statuses"][0]["strike"]["triple_names"][0]

    def said(name):
        ch = dispatch(armed(buy(hero(), "spirited_charge"), name=name), "activate_status", sid="spirited_charge").state
        r = row(ch)
        return rt.damage_formula(str, r, mods=st.mods_of(lambda k, **kw: k, stk.chosen(ch, ch, ar.target_of(r))))
    return said("W"), said("Long " + lance)


@S.case("swift", "Deadly Aim: switching it on in a fight takes 1 action, out of a fight none; with no action left it is refused", (1, 0, "not_enough_actions"))
def _():
    from wp.commands.action_cmds import actions_current
    ch = buy(hero(), "deadly_aim")
    spent = lambda c: actions_current(c) - actions_current(dispatch(c, "activate_status", sid="deadly_aim").state)      # noqa: E731
    fight = replace(ch, in_combat=True)
    try:
        dispatch(replace(fight, actions_current=0), "activate_status", sid="deadly_aim")
    except CommandError as e:
        return spent(fight), spent(ch), e.reason


@S.case("saved", "a saved hero keeps the choice, the base dice and the numbers", (True, 17, "1d8+3d8"))
def _():
    from wp.storage import character_io as cio
    ch = choose(armed(buy(hero(), "greater_vital_strike", "improved_critical"), crit_range=19), "basic_simple")
    back = cio.loads(cio.dumps(ch))
    back = back[0] if isinstance(back, tuple) else back
    return back.feats == ch.feats, row(back)["crit_range"], rt.damage_formula(str, technique(back, "greater_vital_strike"))


if __name__ == "__main__":
    sys.exit(S.run())
