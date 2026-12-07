"""Package 45 P3: Koldun (Wp_claude/RULES/classes_src/koldun.txt, RULES/classes.md; owner D-C1 / D-C2).
Numbers by hand from the owner lines quoted in each case (in English here; the code files are ASCII).
Hero: Cha 14 (mod +2), other stats 10, level 1, hit die 4, training 2000.
Run: python Wp_claude/tests/model/test_pkg45c.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import class_kit as ck  # noqa: E402

from wp.commands import dispatch  # noqa: E402
from wp.commands.spell_cmds import new_spell_price  # noqa: E402
from wp.model import body_view as bv  # noqa: E402
from wp.model import class_view as cv  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402

S = Suite("test_pkg45c")


def koldun(level=1, *aids):
    ch = ck.pack(ck.hero(stats={"cha": 14}), "koldun_1").state
    return ck.at(ck.taken(ch, *aids), level=level)


def _head():
    ch = koldun()
    ci = ch.class_info
    return ci.hit_die, dv.hp_max(ch), ci.own_professionalism, cv.view(ch)["class"].get("skill_points", "none")


# owner: "Kost' hitov: d4"; own professionalism; package 46 owner Q337: "the list of class skills, weapons, armor,
# skill points is not needed in the classes" (the view has no skill points)
S.case("head", "Koldun: hit die d4 (HP 4 at level 1, Con 10), own professionalism; no skill points in the class view",
       (4, 4, True, "none"))(_head)


def _prof():
    ch = koldun(3)
    out = []
    for _ in range(3):
        ch = dispatch(ch, "buy_professionalism").state
        out.append((ck.number(ch, "spell_dc_base"), ck.number(ch, "prof_circle_up")))
    return ck.number(koldun(3), "spell_dc_base"), out, ch.training, ck.refused(ch, "buy_professionalism")


# owner: "Each odd time you take professionalism, raise the DC of your spells by 1; each even one - learn a spell one
# circle above your possible". DC without the circle 10 + Cha 2 = 12; 1st (odd) 13; 2nd (even) 13, one spell up;
# 3rd (odd) 14; 300 each: 2000 - 900 = 1100; level 3: a 4th is allowed with a warning (package 49 owner: by number,
# "Warnings, never blocks"; it was refused by Q105 before)
S.case("professionalism", "odd purchase DC +1, even a spell a circle up: 12 -> (13, 0), (13, 1), (14, 1); 1100 left; "
       "the 4th at level 3 warns", (12, [(13, 0), (13, 1), (14, 1)], 1100, "allowed"))(_prof)


def _approach():
    return (ck.number(koldun(1, "koldun_tauma_shield"), "approach_dc"),
            ck.number(koldun(5, "koldun_thanato_idol"), "approach_dc"),
            ck.number(koldun(6, "koldun_eldri_hate"), "approach_dc"))


# owner: "the save DC is 10 + CHA + half the koldun level": level 1: 10 + 2 + 0 = 12; level 5: 10 + 2 + 2 = 14;
# level 6: 10 + 2 + 3 = 15
S.case("approach-dc", "approach DC 10 + Cha + level / 2: level 1 -> 12, level 5 -> 14, level 6 -> 15", (12, 14, 15))(
    _approach)


def _barrier():
    return [ck.pool(koldun(n, "koldun_tauma_barrier"), "tauma_barrier")[1] for n in (1, 2, 3, 4, 6)]


# owner Taumaturgija: barrier charges "equal to the koldun level / 3 (round up)": 1/3 -> 1, 2/3 -> 1, 3/3 = 1,
# 4/3 -> 2, 6/3 = 2
S.case("tauma-barrier", "barrier charges max level / 3 rounded up: levels 1, 2, 3, 4, 6 -> 1, 1, 1, 2, 2",
       [1, 1, 1, 2, 2])(_barrier)


def _exo():
    ch = koldun(3, "koldun_exo_charge", "koldun_exo_echo")
    c = dispatch(ch, "start_combat").state
    e = dispatch(c, "gain_pool", pid="exo_echo", amount="11").state
    return ck.pool(ch, "exo_mana"), ck.pool(c, "exo_mana"), ck.number(e, "echo_dc")


# owner Ekzomansija: temporary mana "2 x koldun level" at the start of a combat (level 3: 6); "+1 DC for every five
# unspent echo points": 11 echo -> 2
S.case("exo", "temporary mana max 2 x 3 = 6, refilled by the combat start (0 -> 6); echo 11 -> DC +2",
       ((0, 6), (6, 6), 2))(_exo)


def _eldri():
    ch = koldun(2, "koldun_eldri_hate", "koldun_eldri_beast")
    h = ck.press(ck.press(ch, "koldun_eldri_hate", "hate_turn"), "koldun_eldri_hate", "hate_turn")
    h3 = ck.press(h, "koldun_eldri_hate", "hate_turn")
    h2 = ck.press(h3, "koldun_eldri_hate", "hate_hit")
    b = ck.press(ch, "koldun_eldri_beast", "beast")
    return ck.pool(h, "eldri_hate"), ck.pool(h3, "eldri_hate"), ck.pool(h2, "eldri_hate")[0], bv.speed(ch), bv.speed(b)


# owner Eldrimansija: hate tokens: +1 at the start of the turn, -1 for an attack against the koldun; "if the number of
# hate tokens exceeds his level" -> the beast; the beast status +5 ft speed; package 49 (owner Q358, a bug): the
# tokens have NO max (a counter: its max reads its current): 2 -> (2, 2), a third -> (3, 3); default speed 20 ft
# (constant speed.base_ft) + 5 = 25
S.case("eldri", "hate tokens: 2, 3 (a counter, no max), -1 -> 2; the beast status speed 20 -> 25",
       ((2, 2), (3, 3), 2, 20, 25))(_eldri)


def _contact():
    ch = koldun(4)
    c = ck.pack(ch, "koldun_2").state
    on = ck.press(c, "koldun_direct_contact", "contact_on")
    return [f.fid for f in c.feats][-1], ck.number(c, "contact_load_minus"), [s.sid for s in on.statuses if s.active]


# owner Prjamoj kontakt (level 2): "the load ... minus half the koldun level": level 4 -> 2; the connected status
S.case("direct-contact", "'Koldun, level 2' pack: Prjamoj kontakt; load minus 4 / 2 = 2; the connect button turns its "
       "status on", ("koldun_direct_contact", 2, ["koldun_contact"]))(_contact)


def _known():
    ch = koldun()
    out = []
    for i in range(3):
        out.append(new_spell_price(ch, 1))
        ch = dispatch(ch, "learn_spell", name="s%d" % i, circle=1).state
    return out, ch.training, new_spell_price(ch, 0), new_spell_price(ck.at(ch, level=3), 1)


# owner: "The number of spells known to the koldun is limited. Exceeding this limit, the koldun spends twice as many
# training points to learn spells." Table level 1: circle 1 -> 2 known; a spell of circle 1 = 20 + 10 x 1 = 30;
# the 3rd one 60 (Q336); 2000 - 30 - 30 - 60 = 1880; circle 0 (4 known, 0 of them) 20; level 3 (3 of circle 1):
# 3 known, 3 >= 3 -> 60
S.case("known-spells", "known spells limit: circle 1 at level 1 = 2: 30, 30, then 60 (1880 left); circle 0 20; level "
       "3 (limit 3, 3 known) 60", ([30, 30, 60], 1880, 20, 60))(_known)


def _eastern():
    ch = koldun(2, "koldun_eastern_no_contact")
    r = ck.pack(ch, "koldun_2")
    return r.info.get("warnings"), [f.fid for f in r.state.feats][-1]


# owner Vostochnyj koldun: "You lose the ability 'direct contact'" (package 46: its own line entry): the level 2 pack
# still adds it (warn, never block) and its result warns
S.case("eastern", "Vostochnyj koldun (the 'lose direct contact' line) + the level 2 pack: Prjamoj kontakt added, the "
       "pack result warns 'excludes'",
       ((("excludes", "koldun_eastern_no_contact", "koldun_direct_contact"),), "koldun_direct_contact"))(_eastern)


if __name__ == "__main__":
    sys.exit(S.run())
