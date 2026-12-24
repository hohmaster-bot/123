"""Package 45 P5: Otstupnik, the class the owner calls the warrior-mage (Wp_claude/RULES/classes_src/otstupnik.txt,
RULES/classes.md; owner D-C1). Numbers by hand from the owner lines quoted in each case (in English here; the code
files are ASCII).
Hero: Int 14 (mod +2), other stats 10, level 1, hit die 6, training 2000, mana 5 of 5; AC 10, attack bonuses 0.
Run: python Wp_claude/tests/model/test_pkg45e.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import class_kit as ck  # noqa: E402

from wp.commands import dispatch  # noqa: E402
from wp.core.damage import Pool  # noqa: E402
from wp.model import class_view as cv  # noqa: E402
from wp.model import defense_view as dfv  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402

S = Suite("test_pkg45e")


def otst(level=1, *aids, **kw):
    ch = ck.pack(ck.hero(die=6, stats={"int": 14}, mana=Pool(5, 5)), "otstupnik_1").state
    return ck.at(ck.taken(ch, *aids), level=level, **kw)


def _head():
    ch = otst()
    ci = ch.class_info
    use = next(f.usage for f in ch.feats if f.fid == "otst_spellcasting")
    return (ci.hit_die, dv.hp_max(ch), ci.own_professionalism, ci.spellbook, use.charges_max,
            ck.number(ch, "spell_dc_base"))


# owner: "Kost' hitov: d6" (HP 6 at level 1); no own professionalism; a spellbook; 5 cantrips a day; spell DC 10 + Int
# 2 = 12 (+ circle); package 46 owner Q337: no class skills / skill points in the class
S.case("head", "Otstupnik: d6 (HP 6), no own professionalism, spellbook, 5 cantrips, DC 12", (6, 6, False, True, 5, 12))(
    _head)


def _pool():
    return ck.pool(otst(), "unstable"), ck.pool(otst(4), "unstable"), dfv.spell_resistance(otst())


# owner: unstable energy max "level + Int modifier" (level 1: 1 + 2 = 3; level 4: 4 + 2 = 6), it "does not restore by
# itself" (starts at 0); "spell resistance 10 + his amount of unstable energy": 10 + 0 = 10
S.case("unstable", "unstable energy max level + Int: 3 (level 1), 6 (level 4); starts 0; SR 10 + 0 = 10",
       ((0, 3), (0, 6), 10))(_pool)


def _gain():
    ch = otst()
    g = ck.press(ch, "otst_unstable", "unstable_day")
    g2 = ck.press(g, "otst_unstable", "unstable_day")
    return ck.pool(g, "unstable")[0], dfv.spell_resistance(g), ck.pool(g2, "unstable")[0], dfv.spell_resistance(g2)


# owner: "once a day, as an action, restore unstable energy equal to the Int modifier": 0 + 2 = 2, SR 12; again: 2 + 2
# = 4 -> the max 3, SR 13
S.case("gain", "the once-a-day button: +Int 2 -> 2 (SR 12); again -> 3, capped at the max (SR 13)", (2, 12, 3, 13))(
    _gain)


def _transfer():
    ch = otst()
    t = dispatch(ch, "transfer_pool_mana", pid="unstable", amount=3).state
    over = ck.refused(t, "transfer_pool_mana", pid="unstable", amount=1)
    back = dispatch(t, "transfer_pool_mana", pid="unstable", amount=-2).state
    short = ck.refused(back, "transfer_pool_mana", pid="unstable", amount=-2)
    return (ck.pool(t, "unstable")[0], t.mana.current, dfv.spell_resistance(t), over, ck.pool(back, "unstable")[0],
            back.mana.current, short)


# owner: "transfer any amount of his free mana into unstable energy and back": mana 5 -> 3 moved: pool 3, mana 2,
# SR 13; one more refused (3 + 1 > 3, Q335); 2 back: pool 1, mana 4; 2 more back refused (the pool has 1)
S.case("transfer", "mana -> unstable 3: pool 3, mana 2, SR 13; +1 refused (over max); back 2: pool 1, mana 4; back 2 "
       "refused (1 left)", (3, 2, 13, "transfer_over_max", 1, 4, "not_enough_need_have"))(_transfer)


def armed(*aids):
    from wp.model.character import Item
    sword = Item(iid="sword", name="Sword", kind="weapon", groups=("fencing",), in_hands=True, damage_medium="1d6")
    return ck.at(otst(1, *aids), items=(sword,))


def _spend():
    ch = dispatch(armed("otst_destab", "otst_shield", "otst_precision"), "gain_pool", pid="unstable",
                  amount="3").state
    d = dispatch(ch, "use_active", fid="otst_destab", aid="pay").state     # package 49 (D-C3): an active button
    s = dispatch(d, "use_active", fid="otst_shield", aid="pay").state      # package 87A2: one press = price + status
    return ck.pool(d, "unstable")[0], ck.pool(s, "unstable")[0], dv.ac(ch), dv.ac(s), ck.refused(
        s, "spend_pool", pid="unstable", n=1)


# owner Destabilizacija costs 2 unstable energy (3 -> 1); Magicheskij shchit costs 1 (1 -> 0) and gives "a shield bonus
# to AC equal to the Int modifier": 10 + 2 = 12; nothing left to pay the next one
S.case("secrets-spend", "Destabilization -2: 3 -> 1; Magic shield -1: 0, AC 10 -> 12; a further spend refused",
       (1, 0, 10, 12, "not_enough_need_have"))(_spend)


def _precision():
    ch = dispatch(otst(1, "otst_precision", "otst_veil"), "gain_pool", pid="unstable", amount="3").state
    p = dispatch(ch, "use_active", fid="otst_precision", aid="pay").state
    v = dispatch(ch, "use_active", fid="otst_veil", aid="pay").state
    return dv.total(ch, "attack"), dv.total(p, "attack"), dv.total(v, "skill", skill="stealth")


# owner Magicheskaja tochnost': "an insight bonus to attacks equal to the Int modifier" (0 -> 2); Tenevaja vual':
# "+5 to stealth"
S.case("precision-veil", "Magic precision: attack bonuses 0 -> 2 (insight, Int); Shadow veil: stealth +5",
       (0, 2, 5))(_precision)


def _picks():
    four = ("otst_destab", "otst_assault", "otst_simplify", "otst_contact")
    one, two = otst(1, *four), otst(2, *four)
    return cv.warnings(one), cv.warnings(two), cv.warnings(otst(5, *four))


# owner: "three magic secrets at the first level, then one more at each even level": pick 3 + level / 2: level 1 -> 3
# (4 taken: over), level 2 -> 4 (none), level 5 -> 5 (1 left)
S.case("secret-picks", "4 secrets: level 1 over (4 of 3); level 2 fine (4 of 4); level 5 one left (4 of 5)",
       ((("group_over", "otstupnik_secret", 4, 3),), (), (("group_left", "otstupnik_secret", 4, 5),)))(_picks)


def _min_level():
    ch = otst(6, "otst_improvisation", "otst_entangle_attack")
    return [w for w in cv.warnings(ch) if w[0] == "below_level"], len(
        [e for e in ck.ABILITIES.values() if e.get("group") == "otstupnik_secret"])


# owner: every secret with a minimum level <= 6 (41): Improvizacija / Oputyvajushchaja ataka "minimum level 6": no
# warning at level 6
S.case("min-level", "secrets with a minimum level 6 at level 6: no warning; 41 secrets in the catalog", ([], 41))(
    _min_level)

if __name__ == "__main__":
    sys.exit(S.run())
