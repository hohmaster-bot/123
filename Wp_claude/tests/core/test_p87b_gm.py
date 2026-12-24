"""Package 87A2 B: a start agreed with the GM (RULES/creation.md "From the GM"). A level of a weapon group costs
30 x difficulty x scale of training whatever the level is; the gift is the base, what is paid stands on it; the numbers are
counted by hand from the rules. Run: python Wp_claude/tests/core/test_p87b_gm.py"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
from _runner import Suite  # noqa: E402

from wp.app import creation as cr  # noqa: E402
from wp.app import creation_drafts as dr  # noqa: E402
from wp.app import creation_gm as gifts  # noqa: E402
from wp.app import creation_rows as rows  # noqa: E402
from wp.app import mastery_data as md  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.app.creation_session import DraftSession  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.model import mastery as mst  # noqa: E402

S = Suite("test_p87b_gm")
TMP = tempfile.mkdtemp(prefix="wp_p87b_")
REAL = Session(os.path.join(TMP, "characters"), os.path.join(TMP, "user"))
FIST = "unarmed_combat"


def draft(race="", cls=""):
    d = cr.new_draft("classic", "Gift")
    d["race"]["id"], d["class"]["id"] = race, cls
    s = DraftSession(REAL, d)
    s.gm_here = True
    return s


def tr(key, **p):
    return key + "".join(" %s" % v for v in p.values())


def grade(s, wid=FIST):
    r = s.dispatch("buy_weapon_grade", **md.node_params(s, wid))
    assert r.ok, r.reason


def left(s):
    return s.character.training


def level(s, wid=FIST):
    return mst.level(s.character, wid)


def price(s):
    return rows._price(s, "buy_weapon_grade", md.node_params(s, FIST))


@S.case("free", "the switch on: a level for nothing; off again: it costs", (1000, 1, True, 2))
def _():
    s = draft()
    s.gm = True
    grade(s)
    free, one = left(s), level(s)
    s.gm = False
    cost = price(s)
    grade(s)
    return free, one, left(s) == 1000 - cost, level(s)


@S.case("base", "bought first, given later: the gift goes under it and the price stays the price of one level", (5, True, 4))
def _():
    s = draft()
    cost = price(s)
    grade(s)
    gifts.set_level(s, FIST, 4)
    return level(s), left(s) == 1000 - cost, gifts.level(s, FIST)


@S.case("list", "the level again = instead of the old one; 0 = the gift goes, the bought level stays", (7, 1, 1))
def _():
    s = draft()
    grade(s)
    gifts.set_level(s, FIST, 4)
    gifts.set_level(s, FIST, 6)
    high, n = level(s), len(gifts.steps(s))
    gifts.set_level(s, FIST, 0)
    return high, n, level(s)


@S.case("other class", "another race and class: the gifts of the training stay", (True, True, 4))
def _():
    s = draft("ragmal", "otstupnik")
    s.gm = True
    assert s.dispatch("catalog_buy", **ui_data.take_params(s, "class_abilities", "otst_sonic")).ok
    gifts.set_level(s, FIST, 4)
    s.set_class("volshebnik")
    s.set_race("mordon")
    return any(f.fid == "otst_sonic" for f in s.character.feats), left(s) == 1000, level(s)


@S.case("many", "more talents than the class allows, armor, a skill, a stat, body: nothing is paid", (1000, "light", 1, 11))
def _():
    s = draft("", "otstupnik")
    s.gm = True
    for eid in ("otst_sonic", "otst_force", "otst_arc", "otst_veil"):
        assert s.dispatch("catalog_add", **ui_data.take_params(s, "class_abilities", eid)).ok, eid
    for command, params in (("buy_armor_grade", {}), ("buy_skill_rank", {"name": "perception"}), ("buy_ability", {"name": "str"}),
                            ("buy_reaction", {})):
        assert s.dispatch(command, **params).ok, command
    ch = s.character
    return ch.training, ch.armor_grade, next(x.ranks for x in ch.skills if x.name == "perception"), ch.abilities["str"].base


@S.case("thing", "a thing for nothing; its own mastery from the GM, the thing comes first in the build", (0, 5, []))
def _():
    s = draft()
    s.gm = True
    got = ui_data.take_params(s, "weapons", ui_data_first(s))
    assert s.dispatch("catalog_buy", **got).ok
    iid = next(i.iid for i in s.character.items if i.iid != "unarmed")
    gifts.set_level(s, mst.named_id(iid), 5)
    return s.character.coins, level(s, mst.named_id(iid)), s.built.refused()


def ui_data_first(s):
    from wp.app import creation_view as cv
    return next(e["id"] for e in cv.entries(s, "weapons") if e["id"] == "dagger")


@S.case("marks", "the row says it and can be taken back; words of the summary", (True, True, "creation.gm.times", 0))
def _():
    s = draft()
    s.gm = True
    s.dispatch("buy_ability", name="str")
    s.dispatch("buy_ability", name="str")
    words = gifts.words(tr, s)
    row = next(r for r in rows.rows(tr, s, "body") if r.gm)
    n = len(words) == 1
    s.remove(row.minus)
    s.remove(next(r for r in rows.rows(tr, s, "body") if r.gm).minus)
    return row.gm, n, words[0].split(" ")[0], len(gifts.steps(s))


@S.case("file", "saved, opened, copied: the same character; a draft of the version before opens with everything paid",
        (True, True, True))
def _():
    s = draft()
    gifts.set_level(s, FIST, 4)
    grade(s)
    path = dr.keep(REAL, s.draft)
    again = DraftSession(REAL, dr.read(path))
    twin = dr.copy(REAL, s.draft["file"], "2")
    copy = DraftSession(REAL, dr.read(dr.path_of(REAL, twin)))
    for d in s.draft["steps"]:
        d.pop("gm", None)
    old = DraftSession(REAL, s.draft)
    same = again.character.weapons == copy.character.weapons and level(again) == 5
    return same, left(again) == left(copy) < 1000, level(old) == 5


if __name__ == "__main__":
    sys.exit(S.run())
