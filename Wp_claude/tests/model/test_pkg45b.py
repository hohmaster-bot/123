"""Package 45 P2: the class catalog structure (RULES/classes.md, owner D-C1 / D-C2 [OWNER 2026-12-07]).
Owner: "digitize class abilities of levels 1-6 as a catalog, like races"; "each option is a single entry with a group
tag and a 'pick N' hint. The app WARNS and never blocks (the GM polices it)".
Hand counts from the owner texts (Wp_claude/RULES/classes_src/), package 46 (owner Q342 "rezh'": every ability of an
option is its own entry): Koldun 3 level 1 abilities + Prjamoj kontakt + Vostochnyj koldun 5 lines + 9 approaches x 2
named abilities = 3 + 1 + 5 + 18 = 27; Volshebnik language + spells + 5 bond items x (the bond + 3 abilities) + 3 bond
creatures x (the bond + 3) + 8 schools (the school + 2 / 3 / 2 / 2 / 2 / 2 / 3 / 2 = 18 quoted abilities) + the
professionalism 4 = 2 + 20 + 12 + 26 + 4 = 64; Otstupnik spells + unstable energy + 41 secrets = 43; 27 + 64 + 43 = 134.
Hero: every stat 10, level 1, training 2000.
Run: python Wp_claude/tests/model/test_pkg45b.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import class_kit as ck  # noqa: E402

from wp.commands import dispatch  # noqa: E402
from wp.model import class_view as cv  # noqa: E402
from wp.model import classes as klass  # noqa: E402
from wp.model import formulas as fx  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_pkg45b")
NEW = ("koldun", "volshebnik", "otstupnik")


def _counts():
    by = {}
    for e in ck.ABILITIES.values():
        by[e["class"]] = by.get(e["class"], 0) + 1
    kinds = sorted(e["id"] for e in ck.PACKS.values() if e.get("pack_kind") == "class_level")
    return ([ck.CLASSES[c]["hit_die"] for c in NEW], len(ck.ABILITIES), [by[c] for c in NEW], kinds)


# owner: Koldun "d4", Volshebnik "d4", Otstupnik "d6"; packs: base of each class + Koldun level 2 (Prjamoj kontakt)
S.case("data", "package 88: + 11 of the Skaut, 19 of the Rejndzher = 275; D-C1: 3 classes (d4, d4, d6); 134 abilities = 27 + 64 + 43 (package 46 cut), + 111 of the Mekhanik (package 89B) = 245; 5 class level packs",
       ([4, 4, 6], 275, [27, 64, 43], ["koldun_1", "koldun_2", "mekhanik_1", "otstupnik_1",
        "reindzher_1", "reindzher_3", "reindzher_4", "reindzher_5", "skaut_1", "skaut_2", "skaut_3", "volshebnik_1"]))(_counts)


def _base_pack():
    r = ck.pack(ck.hero(), "koldun_1")
    ch = r.state
    return (r.info["added"], ch.class_id, ch.class_info.hit_die, ch.class_info.typed_numbers,
            sorted({f.source for f in ch.feats}), ch.training)


S.case("base-pack", "classes.md: 'Koldun, level 1 (base)' = the class entry + the fixed level 1 abilities, free by Add",
       (("koldun", "koldun_spellcasting", "koldun_discard_materials", "koldun_mana_regen"), "koldun", 4, False,
        ["class:koldun"], 2000))(_base_pack)


def _again():
    ch = ck.pack(ck.hero(), "koldun_1").state
    r = ck.pack(ch, "koldun_1")
    other = ck.refused(ch, "catalog_add", kind="classes", entry=ck.CLASSES["volshebnik"])
    buy = ck.pack(ck.hero(), "otstupnik_1", buy=True).state.training
    return r.info["added"], len(r.info["skipped"]), other, buy


# one class (no multiclass): the same class again is skipped, another class refused; the class packs have no price
S.case("one-class", "classes.md: the same pack again adds nothing (4 skipped); another class refused; Buy of a base "
       "pack pays 0 (2000 left)", ((), 4, "class_other", 2000))(_again)


def _typed():
    ch = ck.at(ck.pack(ck.hero(), "koldun_1").state, level=4, bab=2, save_base={"will": 4})
    return klass.bab(ch), klass.save_base(ch, "will"), klass.save_base(ch, "fort")


# package 102, A3 [OWNER 30 Dec]: the numbers of the class table, not of the sheet: the Koldun at level 4: +2, Will +4, Fort +1
S.case("typed-numbers", "package 102: BAB and saves of the table of the class (level 4: BAB 2, Will 4, Fort 1)",
       (2, 4, 1))(_typed)


def _over_left():
    k = ck.packed(ck.hero(), "koldun_1", "koldun_tauma", "koldun_exo")
    o = ck.pack(ck.hero(die=6), "otstupnik_1").state
    o1 = ck.taken(o, "otst_destab")
    o6 = ck.at(o1, level=6)
    return cv.warnings(k), cv.warnings(o1), cv.warnings(o6)


# owner D-C2: "The player picks ONE of the 9 approaches" (two approach packs = 2 options of 4 abilities); Otstupnik "three secrets at level 1, then one at each even
# level": pick 3 + level / 2 -> level 1: 3, level 6: 6
S.case("groups", "warn, never block: 2 approaches of pick 1 -> over (2, 1); 1 secret at level 1 -> 1 of 3; level 6 "
       "-> 1 of 6", ((("group_over", "koldun_approach", 2, 1),), (("group_left", "otstupnik_secret", 1, 3),),
                     (("group_left", "otstupnik_secret", 1, 6),)))(_over_left)


def _checks():
    o = ck.pack(ck.hero(die=6), "otstupnik_1").state
    r = ck.take(o, "otst_improvisation")
    bile = ck.taken(o, "otst_bile")
    k = ck.taken(ck.pack(ck.hero(), "koldun_1").state, "koldun_direct_contact", "koldun_eastern_no_contact")
    return (r.info["warnings"][-1], [w for w in cv.warnings(bile) if w[0] == "needs"],
            [w for w in cv.warnings(k) if w[0] == "excludes"])


# owner: Improvizacija "minimum level 6"; Zhelch' after Nestabil'nyj udar; Vostochnyj koldun "you lose the ability
# 'direct contact'" -> warnings, every ability is still taken
S.case("checks", "warnings: below level (6 > 1), needs (otst_unstable_strike), excludes (koldun_direct_contact)",
       (("below_level", "otst_improvisation", 6, 1), [("needs", "otst_bile", "otst_unstable_strike")],
        [("excludes", "koldun_eastern_no_contact", "koldun_direct_contact")]))(_checks)


def _repeat():
    o = ck.pack(ck.hero(die=6), "otstupnik_1").state
    o2 = ck.taken(o, "otst_learn_magic", "otst_learn_magic", "otst_learn_magic")
    once = ck.refused(ck.taken(o, "otst_destab"), "catalog_add", kind="class_abilities",
                      entry=ck.ABILITIES["otst_destab"])
    adv = ck.taken(o2, "otst_learn_magic_adv")
    return ([f.fid for f in o2.feats if f.fid.startswith("otst_learn")], cv.groups(o2)["otstupnik_secret"], once,
            [w for w in cv.warnings(adv) if w[0] == "needs"])


# owner: Izuchenie magii "can be taken several times": copies <id>_2, <id>_3, each counts in the group (3 of 3);
# a copy satisfies the needs of the advanced one
S.case("repeatable", "a repeatable secret 3 times: ids _2 / _3, group 3 of 3; another secret twice refused; needs met",
       (["otst_learn_magic", "otst_learn_magic_2", "otst_learn_magic_3"], (3, 3), "feat_already_sheet", []))(_repeat)


def _counter():
    ch = ck.taken(ck.pack(ck.hero(), "koldun_1").state, "koldun_exo_echo")
    c = dispatch(ch, "gain_pool", pid="exo_echo", amount="7").state
    c2 = dispatch(c, "adjust_value", resource="pool:exo_echo", delta=4).state
    c3 = dispatch(c2, "spend_pool", pid="exo_echo", n=5).state
    return ck.pool(ch, "exo_echo"), ck.pool(c, "exo_echo"), ck.pool(c2, "exo_echo")[0], ck.pool(c3, "exo_echo")[0]


# a counter (no max, max ""): echo points of Ekzomansija; 0 -> +7 -> +4 = 11 -> -5 = 6; its max reads as its current
S.case("counter", "a counter pool: 0 (max 0), gain 7 -> 7 (max 7), +4 -> 11, spend 5 -> 6", ((0, 0), (7, 7), 11, 6))(
    _counter)


def _vars():
    ch = ck.taken(ck.pack(ck.hero(), "koldun_1").state, "koldun_exo_echo")
    c = dispatch(ch, "gain_pool", pid="exo_echo", amount="12").state
    c = ck.at(c, professionalism=3, overload=2)
    return (fx.safe_value("pool:exo_echo / 5", c), fx.safe_value("professionalism * 10", c),
            fx.safe_value("overload + 1", c), fx.safe_value("pool:nope", c))


# formulas read pool:<id> (12 / 5 = 2, whole division), professionalism (3 x 10), overload (2 + 1); an unknown pool -> 0
S.case("variables", "formula variables: pool:exo_echo 12 / 5 = 2; professionalism 3 x 10 = 30; overload 2 + 1 = 3; "
       "pool:nope (no such pool) reads 0", (2, 30, 3, 0))(_vars)


def _save():
    ch = ck.taken(ck.pack(ck.hero(die=6), "otstupnik_1").state, "otst_destab", "otst_learn_magic", "otst_learn_magic")
    back = cio.loads(cio.dumps(ch))
    f = next(x for x in back.feats if x.fid == "otst_destab")
    return back == ch, f.group, f.pick, f.class_level, [n.nid for n in f.numbers], back.class_info.cid


S.case("save-load", "save -> load keeps the class, the group / pick / level / numbers of a class ability",
       (True, "otstupnik_secret", "3 + level / 2", 1, ["bonus"], "otstupnik"))(_save)


def _view():
    ch = ck.packed(ck.hero(), "koldun_1", "koldun_tauma")
    v = cv.view(ch)
    return (v["class"]["id"], v["class"]["hit_die"], [a[0] for a in v["abilities"]], v["groups"], v["warnings"])


S.case("view", "view class: the class head, the abilities in the order taken, the group 1 of 1 (one option of two "
       "abilities), no warnings", ("koldun", 4, ["koldun_spellcasting", "koldun_discard_materials", "eschew_materials", "koldun_mana_regen",
                                                 "koldun_tauma_shield", "koldun_tauma_barrier"],
        {"koldun_approach": (1, 1)}, ()))(_view)

def _all():
    out = []
    for cid, pid in (("koldun", "koldun_1"), ("volshebnik", "volshebnik_1"), ("otstupnik", "otstupnik_1")):
        ch = ck.pack(ck.hero(), pid).state
        for aid, e in ck.ABILITIES.items():
            if e["class"] == cid and aid not in {f.fid for f in ch.feats}:
                ch = ck.take(ch, aid).state
        out.append(len(cv.class_feats(ch)))
    return out


# every ability of the data fits the character (effects, statuses, pools, triggers): all taken onto one sheet each
S.case("all-take", "every class ability is taken without a refusal: 27 + 1 feat it brings (package 87B), 64, 43 on the three sheets", [28, 64, 43])(
    _all)

if __name__ == "__main__":
    sys.exit(S.run())
