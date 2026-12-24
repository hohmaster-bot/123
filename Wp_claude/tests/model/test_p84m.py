"""Package 84 part B: the end of a mission - a chance not to lose item HP, rolled thing by thing; the sections of the
result; one undo. Run: python Wp_claude/tests/model/test_p84m.py"""
import os
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import mission_text  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.core import dice  # noqa: E402
from wp.core.effects import Effect  # noqa: E402
from wp.model import mission  # noqa: E402
from wp.model.character import Character, Item  # noqa: E402

S = Suite("test_p84m")
TMP = tempfile.mkdtemp(prefix="wp_p84m_")


class Fixed:
    """The dice of a test: the given results one after another."""
    def __init__(self, *values):
        self.values = list(values)

    def randint(self, a, b):
        return self.values.pop(0)


def hero(tag, items):
    s = Session(os.path.join(TMP, tag, "c"), os.path.join(TMP, tag, "s"))
    s.character = Character(name="B", items=tuple(items))
    s.dispatch("catalog_add", kind="mechanics", entry=ui_data.catalog_entry(s, "mechanics", "ranniag"))
    return s


def things(n=4, hp=2):
    return [Item("t%d" % i, "T%d" % i, equipped=True, hp=hp) for i in range(1, n + 1)]


def fist(s, iid="t1"):
    s.dispatch("set_item_org", iid=iid, entry=ui_data.catalog_entry(s, "organizations", "iron_fist"))
    s.dispatch("tick_org_line", oid=s.character.organisations[0].oid, lid="materialism", on=True)


def left(s):
    return [it.hp_current if it.hp_current is not None else it.hp for it in s.character.items]


def tr(key, **p):
    return key + "".join(" %s=%s" % (k, p[k]) for k in sorted(p))


def _b1():
    s = hero("b1", things())
    fist(s)
    with dice.using(Fixed(43, 88, 70, 71)):
        r = s.dispatch("end_mission")
    return r.ok, r.info["chance"], r.info["brand"] != "", left(s), r.info["saved"], r.info["roll_values"]


S.case("b1", "the package's example: chance 70, rolls 43, 88, 70, 71 for four things of 2 HP -> 2, 1, 2, 1",
       (True, 70, True, [2, 1, 2, 1], ("T1", "T3"), (43, 88, 70, 71)))(_b1)


def _b2():
    s = hero("b2", things(2))
    with dice.using(Fixed()):
        r = s.dispatch("end_mission")
    return r.info["chance"], r.info["roll_values"], left(s), mission_text.rolls(tr, r.info)


S.case("b2", "no chance: nothing is rolled, every thing loses 1 HP", (0, (), [1, 1], ""))(_b2)


def _b3():
    s = hero("b3", things(2) + [Item("ch", "Charm", equipped=True, slot="neck", effects_off=(Effect("no_wear_chance_pct", 90),)),
                                Item("low", "Low", equipped=True, slot="back", effects_off=(Effect("no_wear_chance_pct", 20),))])
    fist(s)
    with dice.using(Fixed(90, 91)):
        r = s.dispatch("end_mission")
    return r.info["chance"], r.info["brand"], left(s)[:2]


S.case("b3", "several sources: the largest chance counts, not added; a result at most the chance saves",
       (90, "", [2, 1]))(_b3)


def _b4():
    s = hero("b4", [Item("seal", "Seal", equipped=True, quantity=1, consumable=True)] + things(2))
    fist(s, "seal")
    with dice.using(Fixed(10, 20)):
        r = s.dispatch("end_mission")
    return r.info["chance"], left(s)[1:], r.info["broke_empty"]


S.case("b4", "the brand is looked at BEFORE the wear: the only thing of the brand is used up by it, the chance still "
       "counts", (70, [2, 2], ("Seal",)))(_b4)


def _b5():
    s = hero("b5", [Item("coat", "Coat", equipped=True, hp=1), Item("water", "Water", carried=True, quantity=3,
                                                                    consumable=True),
                    Item("kit", "Kit", equipped=True, quantity=1, consumable=True, delete_when_empty=True),
                    Item("shield", "Shield", equipped=True, hp=2), Item("chest", "Chest", hp=5, carried=False)])
    before = s.character.items
    r = s.dispatch("end_mission")
    lines = mission_text.lines(tr, r.info)
    names = [it.name for it in s.character.items]
    s.undo()
    return lines, names, s.character.items == before


S.case("b5", "the sections: lost HP with left of most, lost charges with what is left, what came to 0 by this wear; a "
       "thing deleted when used up is named before it goes; one undo brings everything back",
       (["mission.lost list=mission.of left=0 most=1 name=Coat, mission.of left=1 most=2 name=Shield n=1",
         "mission.spent list=Water (2), Kit (0) n=1",
         "mission.broke list=mission.no_hp name=Coat, mission.no_charges name=Kit"],
        ["Coat", "Water", "Shield", "Chest"], True))(_b5)


def _b6():
    s = hero("b6", [Item("chest", "Chest", hp=5, carried=False), Item("dead", "Dead", equipped=True, hp=2, hp_current=0)])
    r = s.dispatch("end_mission")
    return mission_text.lines(tr, r.info)


S.case("b6", "nothing changed: one line; a thing already at 0 is not listed again", ["mission.nothing"])(_b6)


def _b7():
    s = hero("b7", things(2))
    fist(s)
    with dice.using(Fixed(5, 99)):
        s.dispatch("end_mission")
    from wp.app import journal_text
    text = journal_text.text(s.character.log[-1], "en")
    return ("Iron" in text or "\u0416" in text, "T1 5" in text, "T2 99" in text, "Lost no HP: T1" in text)


S.case("b7", "the journal line holds the same sections and the rolls", (True, True, True, True))(_b7)


def _b8():
    s = hero("b8", things(1))
    old = Character().log
    s.dispatch("end_mission")
    e = replace(s.character.log[-1], result={"items": ("t1",)})
    from wp.app import journal_text
    return journal_text.text(e, "en"), old


S.case("b8", "a line written before this package (no report in it) reads as it did", ("Mission ended", ()))(_b8)


def _b9():
    s = hero("b9", things(3))
    fist(s)
    seen = []
    with dice.using(Fixed(100, 1, 100)):
        _ch, report = mission.wear(s.character, 1, 1)
    seen.append((report["saved"], report["hp_left"]))
    return seen


S.case("b9", "one roll for each thing", [(("T2",), (1, 1))])(_b9)

sys.exit(S.run())
