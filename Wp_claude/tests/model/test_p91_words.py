"""Package 91, point 5. What was only words is counted (RULES/classes.md "Package 91"). Numbers by hand from the texts of
the abilities (circle 2 = 3 mana, 3 balance, 2 overload; the table of the circles).
Run: python Wp_claude/tests/model/test_p91_words.py"""
import glob
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from dataclasses import replace  # noqa: E402

from _runner import Suite  # noqa: E402
import class_kit as k  # noqa: E402

from wp.app import throw_rows as tw  # noqa: E402
from wp.commands import CommandError, action_cmds, dispatch  # noqa: E402
from wp.core.damage import Pool  # noqa: E402
from wp.core.effects import TICKS, Status  # noqa: E402
from wp.model import ac_zones_view as az  # noqa: E402
from wp.model import actives as ac  # noqa: E402
from wp.model import effect_reminders as er  # noqa: E402
from wp.model.character import Spell  # noqa: E402

S = Suite("test_p91_words")
DATA = os.path.join(HERE, "..", "..", "..", "wp", "catalog", "data")
RACE = {e["id"]: e for f in glob.glob(os.path.join(DATA, "race_abilities", "*.json"))
        for e in json.load(io.open(f, encoding="utf-8"))["entries"]}
MAGE, WARLOCK = "volshebnik_1", "koldun_1"


def caster(pack, *abilities, **kw):
    ch = k.taken(k.packed(k.hero(die=6, stats={"int": 16, "con": 14}), pack), *abilities)
    spells = tuple(Spell("s%d" % c, "Spell %d" % c, circle=c) for c in (1, 2, 3))
    return replace(ch, **dict(dict(level=5, hp_current=20, balance_current=20, mana=Pool(20, 20), spells=spells), **kw))


def race(rid, **kw):
    return replace(dispatch(k.hero(die=10), "catalog_add", kind="race_abilities", entry=RACE[rid]).state, **kw)


def press(ch, fid, aid, **kw):
    return dispatch(ch, "use_active", fid=fid, aid=aid, **kw).state


def cast(ch, circle, *ticks):
    return dispatch(ch, "cast_spell", spid="s%d" % circle, ticks=ticks)


def left(ch):
    return ch.hp_current, ch.mana.current, ch.balance_current, ch.overload


def zone(ch, n):
    """The AC against a melee attack from the cell n."""
    return az.cells(ch)[str(n)]["full"]


def is_refused(fn):
    try:
        fn()
    except CommandError as e:
        return e.reason
    return "allowed"


@S.case("chain", "outside a fight (no overload), the chain of the mage: 1 mana and 1 balance off every spell, never below 1; circle 1 costs 1 and stays",
        ((20, 17, 17, 0), (20, 18, 18, 0), (20, 19, 19)))
def _():
    ch, t = caster(MAGE, "volsh_bond_book_3"), ("volsh_bond_book_3", "chain")
    return left(cast(ch, 2).state), left(cast(ch, 2, t).state), left(cast(ch, 1, t).state)[:3]


@S.case("tears", "HP for mana: circle 2 = 4 HP, 4 balance on top of its 3, no mana; half of 20 HP goes to an ally",
        ((16, 20, 13, 0), 10))
def _():
    ch = caster(WARLOCK, "koldun_sacro_tears")
    return left(cast(ch, 2, ("koldun_sacro_tears", "tears")).state), press(ch, "koldun_sacro_tears", "give").hp_current


@S.case("reserve", "a spell kept in the thing is paid when it is kept, one action and free when it is let out, once",
        ((20, 17, 17, 0), True, (0, 0, 0), 1, False, "press_nothing_kept"))
def _():
    ch = caster(MAGE, "volsh_bond_jewelry_1")          # (a combat cuts his balance to its most: only the price is compared)
    kept = cast(ch, 2, ("volsh_bond_jewelry_1", "keep")).state
    fight = dispatch(kept, "start_combat").state
    r = dispatch(fight, "use_active", fid="volsh_bond_jewelry_1", aid="release")
    on = lambda c: any(s.active and s.source_ref == "spell:s2" for s in c.statuses)     # noqa: E731
    free = tuple(a - b for a, b in zip(left(fight)[1:], left(r.state)[1:]))
    return left(kept), on(kept), free, action_cmds.actions_current(fight) - action_cmds.actions_current(r.state), on(
        r.state), is_refused(lambda: press(r.state, "volsh_bond_jewelry_1", "release"))


@S.case("armor", "armor of geomancy: circles 2 and 3 cast on him = +2, then +5 to the AC; off = gone, the next one starts anew",
        (2, 5, 0, 1))
def _():
    ch = caster(WARLOCK, "koldun_geo_armor")
    base, out = zone(ch, 2), []
    for n in (2, 3):
        ch = press(ch, "koldun_geo_armor", "self", asked=n)
        out.append(zone(ch, 2) - base)
    ch = dispatch(ch, "remove_status", sid="geo_armor").state
    return tuple(out) + (zone(ch, 2) - base, zone(press(ch, "koldun_geo_armor", "self", asked=1), 2) - base)


@S.case("front", "the front of ceramancy is said at every cast with the circle, it is no button", (1, True, 0))
def _():
    ch = caster(WARLOCK, "koldun_cerano_front")
    said = tw.notes(ch, (), 3)
    return len(said), "+3" in said[0], sum(1 for r in ac.rows(ch) if r[0] == "koldun_cerano_front")


@S.case("muse", "3 mana = 1 spirit for the muse; another muse = 1 OV; short = refused", (17, 1, "not_enough_resource"))
def _():
    ch = caster(MAGE, "volsh_muse", "volsh_muse_1", ov=2)
    return (press(ch, "volsh_muse_1", "pay").mana.current, press(ch, "volsh_muse", "change").ov,
            is_refused(lambda: press(replace(ch, mana=Pool(2, 20)), "volsh_muse_1", "pay")))


@S.case("avatar", "the end of an operation: a seed sprouts for nothing; without a seed 1 comfort", ((1, False), (True, 0, 0)))
def _():
    ch = caster(MAGE, "volsh_avatar_1", comfort_current=0, training=1000)
    seed = dispatch(ch, "buy_seed", name="Rage").state
    done = press(seed, "volsh_avatar_1", "sprout")
    none = press(ch, "volsh_avatar_1", "sprout")
    return (none.comfort_current, bool(none.seeds)), (done.seeds[0].sprouted, done.comfort_current, seed.training - done.training)


@S.case("science", "the mute of technology: 20 % = 1 round of overload: 0, 20, 50, 60", (0, 1, 2, 3))
def _():
    ch = caster(MAGE, "volsh_prof_science")
    return tuple(press(ch, "volsh_prof_science", "turn", asked=n).overload for n in (0, 20, 50, 60))


@S.case("hand", "the rounds of a called creature stay while the field mark is there, else they run", (3, 2))
def _():
    ch = caster(MAGE, "volsh_school_conjuration", "volsh_school_conjuration_1")
    ch = dispatch(ch, "create_creature", fields={"name": "Hawk", "tier": "simple", "hp_max": "4"}).state
    ch = replace(ch, in_combat=True, overload=3, creatures=tuple(replace(c, rounds=3, rounds_left=3, active=True) for c in ch.creatures))
    marked = dispatch(ch, "activate_status", sid="volsh_field_mark").state
    return tuple(dispatch(c, "tick").state.creatures[0].rounds_left for c in (marked, ch))


@S.case("analytics", "the field of analytics is reminded only with the mark", (True, False))
def _():
    ch = replace(caster(MAGE, "volsh_school_divination", "volsh_school_divination_1"), overload=3)
    marked = dispatch(ch, "activate_status", sid="volsh_field_mark").state
    return tuple(any(r[0] == "reminder.analytics" for r in er.reminders(c)) for c in (marked, ch))


@S.case("blood", "4 HP = the poison of 2 rounds is 1 round shorter, then over; nothing to shorten = refused",
        ((6, 1, True), (2, False), "press_no_debuff"))
def _():
    ch = race("blood_cleansing", statuses=(Status("Poison", "poison", kind="debuff", duration=TICKS, full_ticks=2, remaining=2),))
    one = press(ch, "blood_cleansing", "cleanse", choice="poison")
    two = press(one, "blood_cleansing", "cleanse", choice="poison")
    s = one.statuses[0]
    return (one.hp_current, s.remaining, s.active), (two.hp_current, two.statuses[0].active), is_refused(
        lambda: press(two, "blood_cleansing", "cleanse"))


@S.case("belly", "food of the item level 5: 50 training, 150 for mana", (50, 150))
def _():
    ch = race("bottomless_belly")
    return tuple(press(ch, "bottomless_belly", a, asked=5).training - ch.training for a in ("eat", "eat_mana"))


@S.case("sea", "2 of 3 actions spent, one of them to break free: it is back; never above the most", (2, 3))
def _():
    ch = dispatch(dispatch(race("sea_predator"), "start_combat").state, "spend_actions", n=2).state
    return tuple(action_cmds.actions_current(press(ch, "sea_predator", "free", asked=n)) for n in (1, 9))


@S.case("horrors", "not to flee: 2 of 3 actions, once per combat; the reminder stands in the combat", (1, "not_enough_charges_have", True))
def _():
    ch = dispatch(race("life_among_horrors"), "start_combat").state
    once = press(ch, "life_among_horrors", "stay")
    return action_cmds.actions_current(once), is_refused(lambda: press(once, "life_among_horrors", "stay")), any(
        r[0] == "reminder.horrors" for r in er.reminders(ch))


@S.case("keeping", "a lowered characteristic warns while HP and BP are above 0; at 0 HP and without the ability it is silent",
        (True, False, False, False))
def _():
    def warned(ch, **kw):
        return "stat_guard" in (dispatch(ch, "edit_ability", name="str", **kw).info.get("warnings") or ())
    ch = race("state_keeping", hp_current=3, bp_current=2)
    return (warned(ch, damage=1), warned(replace(ch, hp_current=0), damage=1), warned(replace(ch, feats=()), damage=1),
            warned(replace(ch, abilities=dict(ch.abilities, str=replace(ch.abilities["str"], damage=2))), damage=1))


def guard(side, own=False):
    """The change of the cells 4, 2, 6, 8 by a shield of +2 in the more arms (own = a shield of +2 in his own hand too)."""
    ch = k.packed(k.hero(die=6, stats={"int": 16, "dex": 14}), "mekhanik_1")
    ch = k.taken(ch, "mekh_arms", "mekh_arms_guard")
    shield = next(e for e in k.cs.load_shipped("armor_shields").entries if e["id"] == "heavy_steel_shield")
    ch = dispatch(ch, "catalog_add", kind="armor_shields", entry=shield).state
    iid = ch.items[-1].iid
    if own:
        ch = dispatch(ch, "catalog_add", kind="armor_shields", entry=shield).state
        ch = dispatch(ch, "equip_hands", iid=ch.items[-1].iid, side="left").state
    ch = dispatch(ch, "use_active", fid="mekh_arms", aid="arms").state
    return ch, press(ch, "mekh_arms_guard", "guard_" + side, choice=iid)


@S.case("guard", "a heavy shield (+2) in the more arms: only its side; with his own shield in front the front stays",
        ((2, 0, 0, 0), (0, 0, 2, 0), (0, 0, 0, 2)))
def _():
    out = []
    for side in ("left", "right", "back"):
        before, after = guard(side)
        out.append(tuple(zone(after, n) - zone(before, n) for n in (4, 2, 6, 8)))
    return tuple(out)


@S.case("two shields", "his own heavy shield covers 1, 2, 4: another one on the left adds nothing, on the right only 6",
        ((0, 0, 0, 0), (0, 0, 2, 0)))
def _():
    out = []
    for side in ("left", "right"):
        before, after = guard(side, own=True)
        out.append(tuple(zone(after, n) - zone(before, n) for n in (4, 2, 6, 8)))
    return tuple(out)


@S.case("repair", "field repair of the Mekhanik works (it fell: the name of a called creature was read without a creature)", True)
def _():
    ch = k.taken(k.packed(k.hero(die=6, stats={"int": 16}), "mekhanik_1"), "mekh_master_field")
    shield = next(e for e in k.cs.load_shipped("armor_shields").entries if e["id"] == "heavy_steel_shield")
    ch = dispatch(ch, "catalog_add", kind="armor_shields", entry=shield).state
    ch = replace(ch, items=tuple(replace(i, durability=5) for i in ch.items))
    a = next(f for f in ch.feats if f.fid == "mekh_master_field").actives[0]
    after = press(ch, "mekh_master_field", a.aid, choice=ch.items[-1].iid)
    return after.items[-1].durability - 5 == int(a.mend.get("hardness", 0))


@S.case("no words", "nothing of the package is left as 'not built yet'", [])
def _():
    out = []
    for f in glob.glob(os.path.join(DATA, "*_abilities", "*.json")):
        out += [e["id"] for e in json.load(io.open(f, encoding="utf-8"))["entries"] if NOT_BUILT in str(e.get("text_only", ""))]
    return out


NOT_BUILT = "\u0435\u0449\u0451 \u043d\u0435 \u043f\u043e\u0441\u0442\u0440\u043e\u0435\u043d\u043e"


if __name__ == "__main__":
    sys.exit(S.run())
