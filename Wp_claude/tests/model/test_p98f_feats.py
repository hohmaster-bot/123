"""Queue task 60 A: the 156 feats of the owner: their needs and prices, the numbers of the switches, the techniques, the buttons. Numbers by
hand from the task and RULES/training.md "The tree of the feats". Run: python Wp_claude/tests/model/test_p98f_feats.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import attack_rows as ar  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.commands.base import CommandError  # noqa: E402
from wp.core import effects as ef  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import feat_needs as fn  # noqa: E402
from wp.model import strike as stk  # noqa: E402
from wp.model.character import AttackRecord, Character, Item  # noqa: E402

S = Suite("test_p98f_feats")
FEATS = {e["id"]: e for e in cs.load_shipped("feats").entries}


class Of:
    def __init__(self, ch):
        self.character = ch


def hero(bab=1, **stats):
    ch = replace(Character(), bab_override=bab, bab=bab, level=max(1, bab), training=100000, in_combat=False)
    return replace(ch, abilities=dict(ch.abilities, **{k: replace(ch.ability(k), base=v) for k, v in stats.items()})) if stats else ch


def buy(ch, *ids, **more):
    for i in ids:
        ch = dispatch(ch, "catalog_buy", kind="feats", entry=FEATS[i], **more).state
    return ch


def on(ch, sid):
    return dispatch(ch, "activate_status", sid=sid).state


@S.case("tree", "156 feats, 12 ways; every parent, need and way names a feat of the catalog; six old ids are kept", (156, 12, [], 6))
def _():
    tree = fn.tree()
    refs = [x for v in tree.values() for x in v["parents"]] + [x for w in fn.paths() for x in w["feats"]]
    refs += [x for v in tree.values() for q in v["reqs"] if q["kind"] == "feat" for x in fn.refs(q)]
    old = ("toughness", "endurance", "finesse_training", "point_blank_shot", "rapid_reload", "two_weapon_fighting")
    return len(tree), len(fn.paths()), [x for x in list(tree) + refs if x not in FEATS], sum(1 for i in old if i in tree)


@S.case("price", "Power Attack (Str 13, BAB 1): Str 10, BAB 0: 200 + 2 * 50 = 300; Str 13: 250; BAB 1 too: 200; Great Cleave without "
        "BAB 4 and Cleave: 300; a price by hand 70; a feat out of the tree keeps its own 100", (300, 250, 200, 300, 70, 100))
def _():
    price = lambda ch, i: 100000 - buy(ch, i).training      # noqa: E731
    return (price(hero(0), "power_attack"), price(hero(0, str=13), "power_attack"), price(hero(1, str=13), "power_attack"),
            price(hero(1), "great_cleave"), 100000 - buy(hero(0), "power_attack", own_price=70).training, price(hero(1), "gramotnost"))


@S.case("own price", "a price below 0 is refused", "out_of_range")
def _():
    try:
        buy(hero(), "power_attack", own_price=-1)
    except CommandError as e:
        return e.reason


@S.case("known", "a need the program cannot know (a priest of an evil god) is said as unknown and is not in the price: 200 + 50 for Iron Will alone", ([None, False], 250))
def _():
    ch, fid = hero(), "welcome_pain"
    return sorted((n.met for n in fn.needs(ch, fid)), key=str, reverse=True), 100000 - buy(ch, fid).training


def armed(ch, grip="one", finesse=False, kind="melee"):
    ch = replace(ch, items=ch.items + (Item(iid="w", name="W", kind="weapon", groups=("basic_simple",), in_hands=True, hand="right", finesse=finesse,
                                            damage_medium="1d8", range_ft=60 if kind == "ranged" else 0),),
                 attacks=(AttackRecord("r", "w", "basic_simple", grip=grip, kind=kind),))
    return ch


def struck(ch):
    """(what the switches add to hit, to the damage) of the weapon in the hands."""
    row = next(r for r in ar.rows(Of(ch)) if r["kind"] == "attack" and r["id"] == "r")
    got = stk.chosen(ch, ch, stk.Target(row["type"], row["group"], row["wkind"], "", False, row["grip"]))
    return sum(stk.number(s, "hit") for s in got), sum(stk.number(s, "flat") for s in got)


@S.case("power", "Power Attack: BAB 1: -1 / +2, both hands +3, light +1; BAB 4: -2 / +4, +6, +2; BAB 20: -6 / +12; a bow: nothing",
        ((-1, 2), (-1, 3), (-1, 1), (-2, 4), (-2, 6), (-2, 2), (-6, 12), (0, 0)))
def _():
    one = lambda bab, *a, **k: struck(armed(on(buy(hero(bab), "power_attack"), "power_attack"), *a, **k))      # noqa: E731
    return (one(1), one(1, "two"), one(1, "one", True), one(4), one(4, "two"), one(4, "one", True), one(20), one(1, "one", False, "ranged"))


@S.case("power cmb", "Power Attack on: the combat maneuver bonus -1 at BAB 1, -2 at BAB 4", (-1, -2))
def _():
    from wp.model import stats_view as stv
    out = []
    for bab in (1, 4):
        ch = buy(hero(bab), "power_attack")
        out.append(stv.cmb(on(ch, "power_attack")).total - stv.cmb(ch).total)
    return tuple(out)


@S.case("aim", "Deadly Aim: BAB 3: -1 / +2; BAB 8: -3 / +6; a sword: nothing", ((-1, 2), (-3, 6), (0, 0)))
def _():
    one = lambda bab, kind: struck(armed(on(buy(hero(bab), "deadly_aim"), "deadly_aim"), kind=kind))      # noqa: E731
    return one(3, "ranged"), one(8, "ranged"), one(3, "melee")


@S.case("expertise", "Combat Expertise is a stance: BAB 1: AC +1, BAB 8: +3; without the stance nothing", (1, 3, 0))
def _():
    def more(bab, stance=True):
        ch = buy(hero(bab), "combat_expertise")
        return dv.ac(dispatch(ch, "set_active_stance", fid="combat_expertise").state if stance else ch) - dv.ac(hero(bab))
    return more(1), more(8), more(8, False)


@S.case("spirit", "own pain 3: 'krepkiy dukh' 2, taken twice 1, four times 0 (never below); another feat is not taken twice", (2, 1, 0, "feat_already_sheet"))
def _():
    from wp.model import body_view as bv
    from wp.core.pain import PainEntry
    ch = replace(hero(), pain=(PainEntry(3),))
    out = [bv.pain_total(buy(ch, *["krepkiy_dukh"] * n)) for n in (1, 2, 4)]
    try:
        buy(ch, "power_attack", "power_attack")
    except CommandError as e:
        return tuple(out) + (e.reason,)


@S.case("reflexes", "Combat Reflexes: one reaction more", 1)
def _():
    from wp.commands.reaction_cmds import reactions_max
    return reactions_max(buy(hero(), "combat_reflexes")) - reactions_max(hero())


@S.case("cleave", "Cleave in a fight: 2 actions, AC -2 for the round; removed with its technique", (2, -2, True, 0))
def _():
    from wp.commands.action_cmds import actions_current
    ch = replace(armed(buy(hero(), "cleave")), in_combat=True)
    r = dispatch(ch, "use_maneuver", mid="cleave", record="r").state
    gone = dispatch(ch, "remove_taken", collection="feats", oid="cleave").state
    return actions_current(ch) - actions_current(r), dv.ac(r) - dv.ac(ch), any(m.mid == "cleave" for m in ch.maneuvers), sum(1 for m in gone.maneuvers if m.mid == "cleave")


@S.case("swings", "Shield of Swings: half the damage, for the round CMD +4 and parry +4", (True, 4, 4))
def _():
    from wp.model import sheet_targets as stg
    from wp.model import stats_view as stv
    ch = armed(buy(hero(), "shield_of_swings"), "two")
    r = dispatch(ch, "use_maneuver", mid="shield_of_swings", record="r").state
    row = next(x for x in ar.rows(Of(ch)) if x["id"] == "shield_of_swings")
    return bool(row.get("halved")) or any(x.get("halved") for x in row["rows"]), stv.cmd(r).total - stv.cmd(ch).total, stg.value(r, "parry")


@S.case("once", "Rapid Shot once a round: the second press is refused, after the tick it goes again; every bow shot of that round has -2", ("special_cooldown", True, -2))
def _():
    ch = replace(armed(buy(hero(), "rapid_shot"), kind="ranged"), in_combat=True)
    hit = lambda x: next(r["to_hit"] for r in ar.rows(Of(x)) if r["id"] == "r")      # noqa: E731
    r = dispatch(ch, "use_maneuver", mid="rapid_shot", record="r").state
    try:
        dispatch(r, "use_maneuver", mid="rapid_shot", record="r")
    except CommandError as e:
        why = e.reason
    dispatch(dispatch(r, "tick").state, "use_maneuver", mid="rapid_shot", record="r")
    return why, True, hit(r) - hit(ch)


@S.case("reroll", "Improved Iron Will: one reroll, back with the long rest", [("long_rest", 1)])
def _():
    return [(r.recharge, r.charges_current) for f in buy(hero(), "improved_iron_will").feats for r in f.rerolls]


@S.case("buttons", "each of the 44 feats of the table of buttons brings a technique, a button, a switch or a reroll", (44, []))
def _():
    ids = ("power_attack cleave great_cleave cleaving_finish improved_cleaving_finish combat_expertise spring_attack whirlwind_attack felling_escape drag_down "
           "felling_smash bodyguard improved_great_fortitude improved_lightning_reflexes improved_iron_will saving_shield dazzling_display gory_finish "
           "deadly_stroke mounted_combat indomitable_mount unseat deadly_aim rapid_shot manyshot warning_shot bullseye_shot stabbing_shot shot_on_the_run "
           "parting_shot pinpoint_targeting bashing_finish hammer_the_gap break_guard two_weapon_feint improved_two_weapon_feint elephant_stomp "
           "improved_ki_throw shield_of_swings binding_throw stunning_fist disengaging_feint disengaging_flourish obratnyy_prizyv_obshchee").split()
    return len(ids), [i for i in ids if not any(FEATS[i].get(k) for k in ("maneuvers", "actives", "statuses", "rerolls"))]


@S.case("press", "every button of every feat can be pressed; no feat brings a silent nothing: a mechanic or 'text_only'", ([], []))
def _():
    bad = []
    for i in fn.tree():
        ch = buy(hero(20), i)
        for f in ch.feats:
            for a in f.actives:
                try:
                    dispatch(ch, "use_active", fid=f.fid, aid=a.aid)
                except CommandError as e:
                    bad.append((i, e.reason))
    keys = ("effects", "statuses", "maneuvers", "actives", "rerolls", "flags", "pools", "text_only")
    return bad, [i for i in fn.tree() if not any(FEATS[i].get(k) for k in keys)]


if __name__ == "__main__":
    sys.exit(S.run())
