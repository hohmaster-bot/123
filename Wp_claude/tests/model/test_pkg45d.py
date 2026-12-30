"""Package 45 P4: Volshebnik (Wp_claude/RULES/classes_src/volshebnik.txt, RULES/classes.md; owner D-C1).
Numbers by hand from the owner lines quoted in each case (in English here; the code files are ASCII). Overload-scaled
bonuses read the CURRENT overload (buffs.md "Value from the current overload").
Hero: Int 16 (mod +3), other stats 10, level 1, hit die 4, training 2000; AC 10, CMD 10, saves 0 (typed 0).
Run: python Wp_claude/tests/model/test_pkg45d.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import class_kit as ck  # noqa: E402

from wp.catalog import store as cs  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.commands.spell_cmds import new_spell_price  # noqa: E402
from wp.model import class_view as cv  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import sheet_numbers as sn  # noqa: E402
from wp.model import stats_view as sv  # noqa: E402

S = Suite("test_pkg45d")


def volsh(level=1, *aids, **kw):
    ch = ck.pack(ck.hero(stats={"int": 16}), "volshebnik_1").state
    return ck.at(ck.taken(ch, *aids), level=level, **kw)


def vpack(level=1, *pids, **kw):
    """Package 46: a Volshebnik with class option packs (a bond, a school ... = every ability of the option)."""
    return ck.at(ck.packed(ck.pack(ck.hero(stats={"int": 16}), "volshebnik_1").state, *pids), level=level, **kw)


def _head():
    ch = volsh()
    ci = ch.class_info
    use = next(f.usage for f in ch.feats if f.fid == "volsh_spellcasting")
    return (ci.hit_die, ci.spellbook, (use.charges_max, use.recharge), ck.number(ch, "spell_dc_base"))


# owner: "Kost' hitov: d4"; "5 cantrips a day" (charges, the long rest); a spellbook (50%); spell DC 10 + Int 3 = 13
# (+ circle); package 46 owner Q337: no class skills / skill points in the classes
S.case("head", "Volshebnik: d4, spellbook, 5 cantrips by the long rest, DC 13", (4, True, (5, "long_rest"), 13))(
    _head)


def _jewelry():
    out = []
    for level, over in ((2, 0), (2, 1), (2, 3), (5, 3)):
        ch = vpack(level, "volsh_bond_jewelry", overload=over)
        out.append((dv.ac(ch), sv.cmd(ch).total))
    return out


# owner Bizhuterija "Magicheskoe sderzhivanie": a luck bonus to AC and CMD equal to the overload, not above the level:
# level 2: overload 0 -> 10; 1 -> 11; 3 -> 12 (capped 2); level 5, overload 3 -> 13
S.case("jewelry", "luck AC / CMD = min(overload, level): (2, 0) 10, (2, 1) 11, (2, 3) 12, (5, 3) 13; CMD + the BAB of the class: 1 at level 2, 2 at level 5",
       [(10, 11), (11, 12), (12, 13), (13, 15)])(_jewelry)


def _staff():
    ch = vpack(3, "volsh_bond_staff", overload=2)
    return ([sv.save(ch, k).total for k in ("fort", "ref", "will")], sv.save(ck.at(ch, overload=0), "will").total,
            ck.pool(ch, "volsh_reservoir")[1])


# owner Posokh "Pole iskazhenij": a bonus to saves equal to the overload (2 -> +2 each, 0 -> 0); Rezervuar magii max
# = level (3)
S.case("staff", "level 3: the class saves 1, 1, 3 + overload 2 -> 3, 3, 5 (overload 0 -> Will 3); reservoir max level 3", ([3, 3, 5], 3, 3))(_staff)


def _familiar():
    ch = volsh(3)
    f = vpack(3, "volsh_familiar")
    return new_spell_price(ch, 2), new_spell_price(f, 2), ck.pool(f, "volsh_mana_grab")[1], ck.number(f, "competence")


# training.md: a new spell 20 + 10 x circle^2, half with a spellbook: circle 2 = 60 / 2 = 30; owner Familiar: a
# discount in training "equal to double the level" (level 3: 6) -> 24; Zakhvat many max level 3; competence
# 3 + level / 3 = 4
S.case("familiar", "spell circle 2: 30 -> 30 - 2 x 3 = 24; mana grab max 3; competence 3 + 3 / 3 = 4",
       (30, 24, 3, 4))(_familiar)


def _avatar():
    one = vpack(1, "volsh_avatar")
    three = ck.at(vpack(3, "volsh_avatar"), hp_rolls=(4, 2, 3))
    return dv.hp_max(volsh()), dv.hp_max(one), dv.hp_max(three)


# owner Avatar "Neuderzhimost'": max HP + level: level 1: 4 + 1 = 5; level 3 (rolls 4 + 2 + 3 = 9) + 3 = 12
S.case("avatar", "max HP + level: 4 -> 5 (level 1); 9 + 3 = 12 (level 3)", (4, 5, 12))(_avatar)


def _school():
    ch = vpack(2, "volsh_school_evocation", overload=2)
    on = ck.press(ch, "volsh_school_evocation", "field_on")
    return (ck.number(ch, "school_dc"), ck.number(ck.at(ch, overload=0), "school_dc"),
            [s.sid for s in ch.statuses if s.active], [s.sid for s in on.statuses if s.active])


# owner: the school abilities "DC as 10 + intelligence + overload": 10 + 3 + 2 = 15 (overload 0: 13); the field mark is
# a status the button turns on
S.case("school", "school DC 10 + Int + overload: 15 (0 -> 13); the mark status off, then on by its button",
       (15, 13, [], ["volsh_field_mark"]))(_school)


def _transmutation():
    ch = vpack(2, "volsh_school_transmutation", overload=3)
    on = ck.press(ch, "volsh_school_transmutation_1", "power_on")
    return dv.total(ch, "attack"), dv.total(on, "attack"), dv.total(on, "damage")


# owner Prevrashchenie "Nechelovecheskaja moshch'" (package 46: its own entry with its own mark button): the mark gives "a bonus to manufactured and natural attacks" equal to the field
# charge (read as the overload, assumption Q340): overload 3 -> attack +3; the natural attack damage + overload is
# situational (listed, never in a total)
S.case("transmutation", "the transmutation mark: attack 0 -> 3 (overload 3); damage stays 0 (situational)",
       (0, 3, 0))(_transmutation)


def _tower_number(ch):
    from wp.model import class_view as cvw
    return next((n[3] for n in cvw.numbers(ch) if n[1] == "tower_slots"), 0)


def _tower():
    ch = vpack(4)
    out = []
    for _ in range(3):         # package 49: the purchases take the packs of numbers 1, 2 (the tower), 3
        ch = dispatch(ch, "buy_professionalism").state
        out.append((sn.base_slots(ch), _tower_number(ch)))
    return sn.base_slots(volsh(4)), out, ch.training


# owner Magicheskaja bashnja: "+2 base slots for each invested professionalism"; package 47 owner "Magicheskaja
# bashnja daet 0 / 4 / 6": base 5; 1 -> 5; 2 -> 5 + 4 = 9; 3 -> 5 + 6 = 11; 300 each: 2000 - 900 = 1100
S.case("tower", "base slots 5; professionalism 1 -> 5 (+0), 2 -> 9 (+4), 3 -> 11 (+6); 1100 left",
       (5, [(5, 0), (9, 4), (11, 6)], 1100))(_tower)


def _tower_status():
    sk = {e["id"]: e for e in cs.load_shipped("skills").entries}
    items = {e["id"]: e for e in cs.load_shipped("items").entries}
    ch = dispatch(vpack(2), "catalog_add", kind="skills", entry=sk["linguistics"]).state
    lab = dispatch(ch, "catalog_add", kind="items", entry=items["volsh_tower_lab"]).state       # package 49: base buffs
    silver = dispatch(ch, "catalog_add", kind="items", entry=items["volsh_tower_silver"]).state
    return (dv.skill_bonus(ch, "linguistics"), dv.skill_bonus(lab, "linguistics"), sv.save(ch, "will").total,
            sv.save(silver, "will").total)


# owner: Laboratorija "+1 to linguistics, magic devices and the art of magic"; Serebrjanaja magija "+1 to saves":
# package 49 (owner "bashnya daet dop. sloty bazy"): base buffs lying at the base; Linguistics (Int, no ranks) = Int mod 3 -> 4
S.case("tower-status", "tower statuses: Laboratory linguistics 3 -> 4; Silver magic Will 3 (the class at level 3) -> 4", (3, 4, 3, 4))(
    _tower_status)


def _bond_group():
    ch = volsh(1, "volsh_bond_book", "volsh_bond_armor", "volsh_muse")
    return list(cv.warnings(ch))


# owner: one bond item, one bond creature, one school: 2 items -> over (2 of 1); the muse 1 of 1 (no warning); a group
# with no option taken yet is not counted
S.case("groups", "two bond items -> over (2, 1); one bond creature -> no warning",
       [("group_over", "volshebnik_bond_item", 2, 1)])(_bond_group)

if __name__ == "__main__":
    sys.exit(S.run())
