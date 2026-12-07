"""Package 46 P1: the class options cut into single abilities plus one ready pack per option, the owner answers on
package 45 (RULES/classes.md "Package 46"; owner 2026-12-07).
Owner Q342: "rezh'" - every ability of a choice option becomes its own catalog entry (approach, bond item, bond
creature, school, the Volshebnik professionalism, Vostochnyj koldun), e.g. "Shchit taumaturgii", "Bar'er taumaturgii",
plus one ready pack per option ("Taumaturgija" = Shchit + Bar'er); the group / pick warnings keep working: an option
counts as taken when any of its abilities is taken; never a block.
Owner Q337: "the list of class skills, weapons, armor, skill points is not needed in the classes".
Owner Q339: the tower base slots; package 47 owner "Magicheskaja bashnja daet 0 / 4 / 6": 1 -> +0, 2 -> +4, 3 -> +6.
Hero: every stat 10 (Volshebnik: Int 16), level 1, training 2000; base slots 5 (constant).
Run: python Wp_claude/tests/model/test_pkg46a.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import class_kit as ck  # noqa: E402

from wp.commands import dispatch  # noqa: E402
from wp.model import class_view as cv  # noqa: E402
from wp.model import sheet_numbers as sn  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_pkg46a")
SHIELD, BARRIER = "\u0429\u0438\u0442 \u0442\u0430\u0443\u043c\u0430\u0442\u0443\u0440\u0433\u0438\u0438", \
    "\u0411\u0430\u0440\u044c\u0435\u0440 \u0442\u0430\u0443\u043c\u0430\u0442\u0443\u0440\u0433\u0438\u0438"
TAUMA = "\u0422\u0430\u0443\u043c\u0430\u0442\u0443\u0440\u0433\u0438\u044f"


def koldun():
    return ck.pack(ck.hero(), "koldun_1").state


def _pack():
    p = ck.PACKS["koldun_tauma"]
    r = ck.pack(koldun(), "koldun_tauma")
    names = [ck.ABILITIES[a]["name"] for a in r.info["added"]]
    return p["name"] == TAUMA, p["pack_kind"], r.info["added"], names == [SHIELD, BARRIER], cv.groups(r.state)


# owner: "Taumaturgija" = Shchit + Bar'er, as race packs do; the option counts once: 1 of 1
S.case("tauma-pack", "the pack 'Taumaturgija' (class_option) gives both abilities; the approach group 1 of 1",
       (True, "class_option", ("koldun_tauma_shield", "koldun_tauma_barrier"), True, {"koldun_approach": (1, 1)}))(
    _pack)


def _alone():
    ch = ck.taken(koldun(), "koldun_tauma_barrier")
    return ([f.fid for f in cv.class_feats(ch)][-1], ck.ABILITIES["koldun_tauma_barrier"]["name"] == BARRIER,
            ck.pool(ch, "tauma_barrier"), cv.groups(ch), cv.warnings(ch))


# owner: a single "Bar'er taumaturgii" alone works: its pool (max level / 3 rounded up: 1 at level 1), the option
# counts as taken (1 of 1), no warning
S.case("barrier-alone", "'Bar'er taumaturgii' taken alone: the feat, its pool (0, 1), the group 1 of 1, no warnings",
       ("koldun_tauma_barrier", True, (0, 1), {"koldun_approach": (1, 1)}, ()))(_alone)


def _two():
    single = ck.taken(koldun(), "koldun_tauma_barrier", "koldun_exo_echo")
    packs = ck.pack(ck.packed(koldun(), "koldun_tauma"), "koldun_pyro")
    return cv.warnings(single), packs.info["warnings"]


# owner: "two approaches give the pick warning" (pick 1): two single abilities of two approaches -> 2 of 1; two
# approach packs -> the second pack result warns (never blocks)
S.case("two-approaches", "two approaches -> group_over (2, 1), by single abilities and in the second pack's result",
       ((("group_over", "koldun_approach", 2, 1),), (("group_over", "koldun_approach", 2, 1),)))(_two)


def _bond():
    base_other = ck.taken(ck.pack(ck.hero(stats={"int": 16}), "volshebnik_1").state, "volsh_bond_book",
                          "volsh_bond_armor_2")
    one = ck.packed(ck.pack(ck.hero(stats={"int": 16}), "volshebnik_1").state, "volsh_bond_staff", "volsh_muse")
    return cv.warnings(base_other), cv.groups(one)


# a bond item is an option of 4 entries (the bond + 3 abilities): the book bond + one armor ability = 2 options of 1;
# the whole staff pack + the whole muse pack = 1 of 1 each
S.case("bond-options", "book bond + an armor ability -> over (2, 1); staff pack + muse pack -> 1 of 1 each",
       ((("group_over", "volshebnik_bond_item", 2, 1),),
        {"volshebnik_bond_item": (1, 1), "volshebnik_bond_creature": (1, 1)}))(_bond)


def _tower():
    ch = ck.at(ck.pack(ck.hero(stats={"int": 16}), "volshebnik_1").state, level=4)
    out = []
    for _ in range(3):         # package 49: by number (the tower comes with the 2nd)
        ch = dispatch(ch, "buy_professionalism").state
        from wp.model import class_view as cvw
        out.append((ch.professionalism, next((n[3] for n in cvw.numbers(ch) if n[1] == "tower_slots"), 0),
                    sn.base_slots(ch)))
    return out


# package 47 owner "Magicheskaja bashnja daet 0 / 4 / 6": 2 x professionalism once >= 2; base slots 5
S.case("tower", "tower slots: professionalism 1 -> +0 (5), 2 -> +4 (9), 3 -> +6 (11)",
       [(1, 0, 5), (2, 4, 9), (3, 6, 11)])(_tower)


def _no_skills():
    ch = koldun()
    head = cv.view(ch)["class"]
    gone = ("class_skills", "skill_points", "proficiency")
    data = [k for e in ck.CLASSES.values() for k in gone if k in e]
    return sorted(k for k in gone if k in head or hasattr(ch.class_info, k)), data, head["hit_die"]


# owner Q337: "the list of class skills, weapons, armor, skill points is not needed in the classes": not in the class
# view, not in the class record, not in any of the 6 class entries (the 3 SAMPLE ones too)
S.case("no-skills", "no class skills / proficiency / skill points in the view, the record or the data", ([], [], 4))(
    _no_skills)


def _options():
    opts = {}
    for e in ck.ABILITIES.values():
        if e.get("option"):
            opts.setdefault(e["option"], set()).add(e["id"])
    packs = {p["id"]: {r.split(":", 1)[1] for r in p["entries"]} for p in ck.PACKS.values()
             if p.get("pack_kind") == "class_option"}
    return len(opts), len(packs), all(packs.get(o) == ids for o, ids in opts.items()), len(set(opts) - set(packs))


# 9 approaches + 5 bond items + 3 bond creatures + 8 schools + Vostochnyj koldun = 26 options (package 49: the
# professionalism is bought BY NUMBER, packs "Professionalizm Volshebnik N", no longer an option);
# every option has one pack that holds exactly its abilities
S.case("option-packs", "26 options, 26 class option packs, each pack = the abilities of its option", (26, 26, True, 0))(
    _options)


def _save():
    ch = ck.taken(koldun(), "koldun_hydro_waves")
    back = cio.loads(cio.dumps(ch))
    f = next(x for x in back.feats if x.fid == "koldun_hydro_waves")
    return back == ch, f.option, f.group


S.case("save-load", "save -> load keeps the option of a cut ability", (True, "koldun_hydro", "koldun_approach"))(_save)


def _eastern():
    r = ck.pack(ck.pack(koldun(), "koldun_2").state, "koldun_eastern")
    return len(r.info["added"]), r.info["warnings"]


# owner Q342: Vostochnyj koldun cut (5 lines, assumption Q345) with one pack; "You lose the ability 'direct contact'":
# the pack result warns, nothing blocked
S.case("eastern-pack", "the Vostochnyj koldun pack adds 5 entries and warns 'excludes' with Prjamoj kontakt",
       (5, (("excludes", "koldun_eastern_no_contact", "koldun_direct_contact"),)))(_eastern)

if __name__ == "__main__":
    sys.exit(S.run())
