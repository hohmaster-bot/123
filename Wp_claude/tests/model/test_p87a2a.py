"""Package 87A2 A: the secrets of the Otstupnik by mechanics. Numbers by hand from RULES/classes_src/otstupnik.txt.
Hero: Int 14 (+2), Str 12 (+1), other stats 10, level 1 (BAB 0 typed by nobody), unstable energy set by the test.
Run: python Wp_claude/tests/model/test_p87a2a.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import class_kit as ck  # noqa: E402

from wp.commands import dispatch  # noqa: E402
from wp.core import ac as acm  # noqa: E402
from wp.core.damage import Pool  # noqa: E402
from wp.model import ability_choice as ach  # noqa: E402
from wp.model import attack_view as av  # noqa: E402
from wp.model import class_view as cv  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import grades  # noqa: E402
from wp.model import maneuver_view as mv  # noqa: E402
from wp.model import spell_view as sv  # noqa: E402
from wp.model import throws as th  # noqa: E402
from wp.model.character import Item, Spell  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_p87a2a")
LEATHER = Item(iid="leather", name="Leather", kind="armor", armor_type="light", armor=2, equipped=True, skill_penalty=-1,
               spell_penalty_mana=1,
               slot="torso")
CHAIN = replace(LEATHER, iid="chain", name="Chain", armor_type="medium", armor=5, skill_penalty=-4, spell_penalty_mana=2)
SWORD = Item(iid="sword", name="Rapier", kind="weapon", groups=("fencing",), in_hands=True, damage_medium="1d6")
BOW = Item(iid="bow", name="Bow", kind="weapon", groups=("bows",), in_hands=True, damage_medium="1d8", attack_kind="ranged")


def hero(level=1, *aids, energy=3, **kw):
    ch = ck.pack(ck.hero(die=6, stats={"int": 14, "str": 12}, mana=Pool(9, 9)), "otstupnik_1").state
    ch = ck.at(ck.taken(ch, *aids), level=level, **kw)
    return ck.at(ch, pools=tuple(replace(p, current=energy) if p.pid == "unstable" else p for p in ch.pools))


def use(ch, aid, act="pay", **kw):
    return dispatch(ch, "use_active", fid=aid, aid=act, **kw).state


def energy(ch):
    return ck.pool(ch, "unstable")[0]


def on(ch):
    return tuple(s.sid for s in ch.statuses if s.active)


def worn(ch):
    """(the penalty on attacks for no proficiency, the extra mana of a spell in this armor, the parry)."""
    return (sum(p for _i, p in dv.non_proficient_penalties(ch)), sv.mana_penalty(ch), dv.ac_input(ch).parry)


base = hero(items=(LEATHER,))
light = hero(1, "otst_simplify", items=(LEATHER,))
medium = hero(1, "otst_simplify", items=(CHAIN,))
S.case("armor none", "without the talent: light armor without proficiency: attacks -1", -1)(lambda: worn(base)[0])
S.case("armor light", "the talent: no penalty, no extra mana, the grade is light, the bought field is as it was",
       (0, 0, "light", "none"))(lambda: worn(light)[:2] + (grades.armor(light), light.armor_grade))
S.case("armor parry", "the parry with the talent = the parry of the bought light grade",
       True)(lambda: worn(light)[2] == worn(replace(base, armor_grade="light"))[2] > worn(base)[2])
S.case("armor medium", "medium armor: the penalty of the armor stays (-4), the spells cost more",
       (-4, True))(lambda: (worn(medium)[0], worn(medium)[1] > 0))
S.case("armor both", "light bought and the talent = the same as the bought one alone (mana apart)", True)(
    lambda: [worn(replace(c, armor_grade="light"))[::2] for c in (light, base)][0] == worn(replace(base, armor_grade="light"))[::2])
S.case("armor gone", "the talent removed: back to the bought grade", ("none", -1))(
    lambda: (lambda c: (grades.armor(c), worn(c)[0]))(dispatch(light, "remove_taken", collection="feats", oid="otst_simplify").state))
S.case("armor next", "the next bought grade over the gift is medium at the usual price of one step", ("medium", True))(
    lambda: (lambda c: (c.armor_grade, light.training - c.training == dispatch(base, "buy_armor_grade").state.training * -1
                        + base.training))(dispatch(light, "buy_armor_grade").state))
adv = hero(6, "otst_simplify", "otst_simplify_adv", items=(CHAIN,))
S.case("armor advanced", "the advanced one: medium armor without penalty and extra mana", (0, 0))(lambda: worn(adv)[:2])


def rapier(ch):
    a = next(x for x in av.all_attacks(ch) if x.weapon == "sword")
    return a.to_hit, a.damage


def destab(level):
    ch = hero(level, "otst_destab", items=(SWORD,), energy=5)
    one = use(ch, "otst_destab")
    two = use(one, "otst_destab", choice="sword")
    return tuple(b - a for a, b in zip(rapier(ch), rapier(one))), rapier(two) == rapier(one), energy(one), energy(two)


S.case("destab 1", "+1/+1 for 2 energy, again it does not add up", ((1, 1), True, 3, 1))(lambda: destab(1))
S.case("destab 5", "four levels above the first: +2/+2", ((2, 2), True, 3, 1))(lambda: destab(5))
S.case("destab empty", "no weapon in the hands: a warning, the energy is paid; not enough energy: refused",
       (("no_weapon_in_hands",), "not_enough_need_have"))(lambda: (
           tuple(dispatch(hero(1, "otst_destab"), "use_active", fid="otst_destab", aid="pay").info["warnings"]),
           ck.refused(hero(1, "otst_destab", items=(SWORD,), energy=1), "use_active", fid="otst_destab", aid="pay")))


def one_press(aid):
    ch = use(hero(1, aid), aid)
    return energy(ch), on(ch)


S.case("one press", "precision, shield, veil, negation: one press = the price and the status",
       [(2, (x,)) for x in ("otst_precision", "otst_shield", "otst_veil", "otst_negation")])(
    lambda: [one_press(x) for x in ("otst_precision", "otst_shield", "otst_veil", "otst_negation")])


def negation():
    ch = use(hero(1, "otst_shield", "otst_negation"), "otst_shield")
    touch = [acm.ac(dv.ac_input(c), acm.TOUCH) for c in (ch, use(ch, "otst_negation"))]
    return touch


S.case("negation", "the shield bonus 2 (Int) counts for the touch AC only with the secret", [10, 12])(negation)


def barrier():
    ch = use(hero(1, "otst_barrier"), "otst_barrier")
    again = use(ch, "otst_barrier")
    return dv.temp_hp_total(ch), energy(ch), dv.temp_hp_total(again), energy(again)


S.case("barrier", "takes the energy of the moment of the press: 3 for the price of 1; again: 2, not 5", (3, 2, 2, 1))(barrier)


def ward():
    ch = hero(5, "otst_school_ward")
    word = ach.options(ch, "list", ch.feats[-1])[0][0]
    ch = dispatch(ch, "set_ability_choice", fid="otst_school_ward", value=word).state
    e = ach.effects(ch.feats[-1])[0]
    return ck.number(ch, "save"), ck.number(ch, "dispel"), word in e.situational, len(ach.options(ch, "list", ch.feats[-1]))


S.case("ward", "level 5: +2 to saves, +10 to dispel checks, the school stands in the name; 8 schools", (2, 10, True, 8))(ward)


def assault():
    ch = hero(1, "otst_assault", items=(SWORD, BOW))
    v = mv.view_one(ch, next(m for m in ch.maneuvers if m.mid == "otst_assault"))
    gone = dispatch(ch, "remove_taken", collection="feats", oid="otst_assault").state
    return [(w.item, w.to_hit - rapier(ch)[0]) for w in v.weapons], len(gone.maneuvers)


S.case("assault", "only the melee weapon, -2 to its attack; goes with the talent", ([("sword", -2)], 0))(assault)


def dice(level, aid, act="pay", choice=""):
    ch = hero(level, aid)
    a = next(x for x in ch.feats[-1].actives if x.aid == act)
    return th.of_active(ch, a, choice)[0]


S.case("dice", "2d6 fire (3d6 at 6); d6+2 sonic (3d6 at 5); 1d4+3 force at 3; line and cone 2d6 at 3; burning 2d6", [
    ("2d6", 0, "fire"), ("3d6", 0, "fire"), ("1d6", 2, "sound"), ("3d6", 2, "sound"), ("1d4", 3, "force"), ("2d6", 0, "acid"),
    ("2d6", 0, "cold"), ("2d6", 0, "fire"), ("1d6", 2, "lightning")])(lambda: [
        dice(1, "otst_unstable_strike", choice="fire"), dice(6, "otst_unstable_strike", choice="fire"), dice(1, "otst_sonic"),
        dice(5, "otst_sonic"), dice(3, "otst_force"), dice(3, "otst_acid_line"), dice(3, "otst_ice_cone"),
        dice(1, "otst_ignite", "burn"), dice(1, "otst_arc")])


def strike():
    ch = dispatch(hero(1, "otst_unstable_strike"), "start_combat").state
    first = use(ch, "otst_unstable_strike", choice="cold", label="cold")
    second = use(first, "otst_unstable_strike")
    hit = dispatch(second, "throw_damage", name="x", ends="otst_charged").state
    return ([(energy(c), c.actions_current, on(c)) for c in (first, second)], on(hit), th.to_hit(ch, "melee_touch")[0])


S.case("strike", "1 energy, 2 actions, the hand is charged; again: an attack (1 action), no energy; the damage ends it; "
       "to hit: Str +1", ([(2, 1, ("otst_charged:cold",)), (2, 0, ("otst_charged:cold",))], (), 1))(strike)


def back(aid, circle, have):
    return energy(use(hero(1, aid, energy=have), aid, asked=circle))


S.case("give back", "circle / 3 rounded up: 1 -> 1, 4 -> 2, 9 -> 3 but not above the maximum 3", [1, 2, 3, 3])(
    lambda: [back("otst_filter", 1, 0), back("otst_collision", 4, 0), back("otst_filter", 9, 0), back("otst_filter", 9, 2)])


def hybrid():
    ch = use(hero(1, "otst_hybrid_shield"), "otst_hybrid_shield", choice="fire", label="fire")
    a = use(ch, "otst_hybrid_shield", "hit", asked=10)
    b = use(a, "otst_hybrid_shield", "hit", asked=30)
    return energy(ch), energy(a), on(a), energy(b), on(b), ck.refused(b, "use_active", fid="otst_hybrid_shield", aid="hit")


S.case("hybrid", "10 damage = 2 energy; 30 damage = all that is left, the shield falls", (
    3, 1, ("otst_hybrid_shield:fire",), 0, (), "status_not_active"))(hybrid)


def cast(aid, circle=1):
    ch = hero(3, aid, energy=5, mana=Pool(9, 9))
    ch = replace(ch, spells=(Spell("ray", "Ray", circle=circle),))
    r = dispatch(ch, "cast_spell", spid="ray", ticks=((aid, "pay"),))
    return 5 - energy(r.state), r.info.get("dc_more", 0)


S.case("ticks", "crushing: 1 energy, DC +2; chaotic: the circle of the spell (2); contact: free", [(1, 2), (2, 0), (0, 0)])(
    lambda: [cast("otst_crushing"), cast("otst_chaotic", 2), cast("otst_contact")])
S.case("ticks apart", "a tick is no press of its own", "active_at_cast")(
    lambda: ck.refused(hero(1, "otst_crushing"), "use_active", fid="otst_crushing", aid="pay"))


def day():
    ch = hero(1, "otst_silent")
    one = use(ch, "otst_silent")
    return energy(one), ck.refused(one, "use_active", fid="otst_silent", aid="pay")


S.case("once a day", "silent magic: one charge a day, no energy", (3, "not_enough_charges_have"))(day)


def old_file(change=None):
    """A character saved by 2026.12.24.4: its abilities taken from the entries of that version; change = the player's own."""
    import json
    with open(os.path.join(HERE, "..", "..", "..", "wp", "rules_data", "entry_changes.json"), encoding="utf-8") as f:
        old = json.load(f)["changes"]["2026.12.24.5"]
    ch = ck.pack(ck.hero(die=6, stats={"int": 14, "str": 12}, mana=Pool(9, 9)), "otstupnik_1").state
    for aid in ("otst_simplify", "otst_precision", "otst_negation", "otst_assault"):
        ch = dispatch(ch, "catalog_add", kind="class_abilities", entry=old[aid]).state
    ch = replace(ch, items=(LEATHER, SWORD))
    ch = change(ch) if change else ch
    data = json.loads(cio.dumps(ch))
    data["app"] = "2026.12.24.4"
    for f in data["character"]["feats"]:       # that version did not know these fields
        for k in ("grants", "does", "choice_options"):
            f.pop(k, None)
    return cio.loads(json.dumps(data))


def opened():
    ch = old_file()
    ch = ck.at(ch, pools=tuple(replace(p, current=3) if p.pid == "unstable" else p for p in ch.pools))
    now = use(ch, "otst_precision")
    gone = dispatch(ch, "remove_taken", collection="feats", oid="otst_negation").state
    return (worn(ch)[:2], on(now), energy(now), [m.mid for m in ch.maneuvers], "otst_negation" in [s.sid for s in ch.statuses],
            "otst_negation" in [s.sid for s in gone.statuses])


S.case("old file", "a file of .4: the armor works, one press, the maneuver and the new status are there and go with it",
       ((0, 0), ("otst_precision",), 2, ["otst_assault"], True, False))(opened)


def mine(ch):
    return replace(ch, feats=tuple(replace(f, text="mine", title="Mine") if f.fid == "otst_simplify" else f for f in ch.feats))


S.case("old file own", "what the player wrote in the record stays, the armor comes all the same", ("mine", "Mine", "light"))(
    lambda: (lambda c: (lambda f: (f.text, f.title))(next(x for x in c.feats if x.fid == "otst_simplify")) + (grades.armor(c),))(
        old_file(mine)))
S.case("saved again", "a file of this version is read as it is: what the player took away does not come back", 0)(
    lambda: len(cio.loads(cio.dumps(replace(old_file(), maneuvers=()))).maneuvers))
SECRETS = [e for e in ck.ABILITIES.values() if e.get("group") == "otstupnik_secret"]
S.case("41", "41 secrets, each with its mark; the levels are 1-6", (41, {"counts": 12, "throws": 9, "casts": 3, "pays": 15,
                                                                         "text": 2}, True))(
    lambda: (len(SECRETS), {k: sum(e["does"] == k for e in SECRETS) for k in ("counts", "throws", "casts", "pays", "text")},
             all(e.get("min_level", 0) <= 6 for e in SECRETS)))
S.case("numbers", "familiar competence 3 at level 1, 4 at 3", [3, 4])(
    lambda: [cv.formula_value(hero(n, "otst_familiar"), "3 + level / 3") for n in (1, 3)])

@S.case("bare-fist", "a sheet without the card of the fist: 1d2 / 1d3 all the same, the attack and the sheet are not touched; another "
        "lost weapon has no dice", (("1d2", "1d3"), 2, ("1d2", "1d3"), (), ("", "")))
def _():
    from wp.model import factory, records as rec
    from wp.model.character import AttackRecord, Character
    old, new = Character(), factory.new_character()
    a = av.attack(old, rec.default_unarmed())
    b = av.attack(new, rec.default_unarmed())
    strong = replace(old, abilities=dict(old.abilities, str=replace(old.abilities["str"], base=14)))
    return (a.dice, av.attack(strong, rec.default_unarmed()).damage, b.dice, old.items,
            av.bare_dice(AttackRecord(rid="x", item="gone", group="contact")))


if __name__ == "__main__":
    sys.exit(S.run())
