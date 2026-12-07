"""Package 48 P1: the fixes of the built classes (owner 2026-12-07).
- Q354 is a BUG: "Kompetenciya famil'yara: Famil'yar volshebnika daet tomu bonus obstoyatel'stv +3 na vybrannyj
  volshebnikom navyk ... Etot bonus rastet na +1 na kazhdom kratnomu tret'emu urovne" -> an EFFECT on the chosen
  skill (Feat.choice, set_ability_choice): 3 + floor(level / 3), type circumstance.
- Q351, owner: "Dlinnyj polnost'yu regenit vse": in Ranniag the long rest restores the energy fully (energy_lost 0).
- Self-review (the report table): Zolotaya magiya "perebrosit' odin brosok v sessiyu" -> a reroll (1, by hand);
  Zashchita ot shkoly "+1 k spasbroskam protiv zaklinanij etoj shkoly ... rastet na +1 na kazhdom kratnom pyatomu
  urovne" -> a situational save effect 1 + level / 5; Izuchenie magii, prodvinutoe "shtraf k Iskusstvu Magii -5 dlya
  etoj proverki" -> a situational skill effect -5.
Numbers by hand: skills.md roll = ranks + stat mod (+3 advanced / specialized); the familiar adds 3 + level / 3
(level 1: 3, level 3: 4, level 6: 5); rest.md balance max = armor 0 + current BP + bonus.
Run: python Wp_claude/tests/model/test_pkg48a.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import class_kit as ck  # noqa: E402

from wp.catalog import store as cs  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.model import blocks as blk  # noqa: E402
from wp.model import class_view as cv  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import reroll_view as rv  # noqa: E402
from wp.model import situational as sit  # noqa: E402
from wp.model import stats_view as sv  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_pkg48a")
SKILLS = {e["id"]: e for e in cs.load_shipped("skills").entries}
MECH = {e["id"]: e for e in cs.load_shipped("mechanics").entries}
FAM = "volsh_familiar_2"


def familiar(level):
    ch = ck.pack(ck.hero(stats={"int": 16}), "volshebnik_1").state
    ch = ck.packed(ch, "volsh_familiar")
    ch = dispatch(ch, "catalog_add", kind="skills", entry=SKILLS["magic_art"]).state
    return ck.at(ch, level=level)


def _competence():
    out = []
    for level in (1, 3, 6):
        ch = familiar(level)
        before = dv.skill_bonus(ch, "magic_art")
        warned = any(w[0] == "choice_needed" and w[1] == FAM for w in cv.warnings(ch))
        chosen = dispatch(ch, "set_ability_choice", fid=FAM, value="magic_art").state
        out.append((dv.skill_bonus(chosen, "magic_art") - before, warned,
                    any(w[0] == "choice_needed" for w in cv.warnings(chosen))))
    return tuple(out)


# owner: +3 circumstance, +1 at every 3rd level: level 1 -> 3, level 3 -> 4, level 6 -> 5; package 49 (owner Q365):
# the skill also counts as specialized and advanced: + 3 (advanced) + ranks = level: 1 + 3 + 3 = 7, 3 + 3 + 4 = 10,
# 6 + 3 + 5 = 14; the class view warns until the skill is chosen, then not
S.case("familiar-skill", "the chosen skill gets 7 / 10 / 14 at levels 1 / 3 / 6 (Q365 spec + adv); warned before",
       ((7, True, False), (10, True, False), (14, True, False)))(_competence)


def _choice_rules():
    ch = familiar(1)
    chosen = dispatch(ch, "set_ability_choice", fid=FAM, value="magic_art").state
    cleared = dispatch(chosen, "set_ability_choice", fid=FAM, value="").state
    back = cio.loads(cio.dumps(chosen))
    return (ck.refused(ch, "set_ability_choice", fid=FAM, value="no_such_skill"),
            ck.refused(ch, "set_ability_choice", fid="volsh_familiar_1", value="magic_art"),
            ck.refused(ch, "set_ability_choice", fid="nope", value="magic_art"),
            dv.skill_bonus(cleared, "magic_art") == dv.skill_bonus(ch, "magic_art"),
            next(f.choice for f in back.feats if f.fid == FAM), back == chosen)


# a pick must be a skill of the character; an ability without a choice refuses; "" clears (the bonus goes away);
# the pick survives save / load
S.case("choice-rules", "unknown skill / no choice / no feat refused; clear removes the bonus; save / load keeps it",
       ("not_found", "no_choice", "not_found", True, "magic_art", True))(_choice_rules)


def _long_rest():
    tired = Character(hp_rolls=(4,), hit_die=4, hp_current=4, bp_current=1, balance_bonus=3, balance_current=2,
                      energy_lost=2)
    r = dispatch(tired, "catalog_add", kind="mechanics", entry=MECH["ranniag"]).state
    rested = dispatch(r, "long_rest").state
    classic = dispatch(tired, "long_rest").state
    return (rested.energy_lost, dv.balance_pool(rested).max, rested.balance_current), classic.energy_lost


# Ranniag: lost 2 -> the long rest restores everything: lost 0, max 0 + BP 1 + 3 = 4, current 4; Classic: the stored
# lost energy is not read and stays as it is (nothing converted, RULES/modules.md)
S.case("long-rest-energy", "Ranniag long rest: lost 0, energy 4/4; Classic keeps the stored 2", ((0, 4, 4), 2))(
    _long_rest)


def _tower_gold():
    ch = ck.pack(ck.hero(stats={"int": 16}), "volshebnik_1").state
    ch = ck.at(ch, level=3)
    gold = next(e for e in cs.load_shipped("items").entries if e["id"] == "volsh_tower_gold")
    on = dispatch(ch, "catalog_add", kind="items", entry=gold).state     # package 49: a base buff (3 slots)
    rows = [r for r in rv.rows(on) if r[0].endswith(":volsh_tower_gold")]
    return len([r for r in rv.rows(ch) if r[0].endswith(":volsh_tower_gold")]), [(r[4], r[5], r[6]) for r in rows]


# owner: "Zolotaya magiya (3): Vy mozhete perebrosit' odin brosok v sessiyu ... perezaryazhaetsya avtomaticheski":
# 1 reroll, refilled by hand (a session is narrative); package 49: shown while the base buff lies at the base
S.case("tower-gold", "Zolotaya magiya: no reroll without the base buff; at the base -> 1/1, recharge manual", (0, [(1, 1, "manual")]))(
    _tower_gold)


def _school_ward():
    out = []
    for level in (1, 4, 5, 10):
        ch = ck.at(ck.taken(ck.pack(ck.hero(stats={"int": 16}), "otstupnik_1").state, "otst_school_ward"),
                   level=level)
        rows = [r[0] for r in sit.situational(ch, "will") if "otst_school_ward" in r[2]]
        out.append((rows, sv.save(ch, "will") == sv.save(ck.at(ck.pack(ck.hero(stats={"int": 16}),
                                                                         "otstupnik_1").state, level=level), "will")))
    return tuple(out)


# owner: +1 vs the school's spells, +1 at every 5th level: 1 -> 1, 4 -> 1, 5 -> 2, 10 -> 3; situational = never in
# the total
S.case("school-ward", "situational save +1 / +1 / +2 / +3 at levels 1 / 4 / 5 / 10, totals unchanged",
       (([1], True), ([1], True), ([2], True), ([3], True)))(_school_ward)


def _learn_adv():
    ch = ck.pack(ck.hero(stats={"int": 16}), "otstupnik_1").state
    ch = dispatch(ch, "catalog_add", kind="skills", entry=SKILLS["magic_art"]).state
    ch = ck.at(ch, level=6)
    adv = ck.taken(ch, "otst_learn_magic", "otst_learn_magic_adv")
    rows = [(int(e.value), e.situational != "") for src, e in blk.active_effects(adv)
            if src == "otst_learn_magic_adv" and e.target == "skill:magic_art"]
    return rows, dv.skill_bonus(adv, "magic_art") == dv.skill_bonus(ch, "magic_art")


# owner: "poluchaet shtraf k Iskusstvu Magii -5 dlya etoj proverki": a situational -5, not in the total
S.case("learn-magic-adv", "situational -5 on Iskusstvo magii, the total unchanged", ([(-5, True)], True))(_learn_adv)

if __name__ == "__main__":
    sys.exit(S.run())
