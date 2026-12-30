"""Package 102 (queue task 84, A3 / A5): the BAB and the saves of the six classes follow their tables (Wp_claude/RULES/classes_src/*.txt, read here
row by row), nobody types them; an old hero with typed numbers keeps them; an own class has choices, not numbers; any skill can be chosen.
ASCII only. Run: python Wp_claude/tests/model/test_p102_class.py"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import class_kit as ck  # noqa: E402

from wp.commands import dispatch  # noqa: E402
from wp.model import classes as klass  # noqa: E402
from wp.model import sources  # noqa: E402

S = Suite("test_p102_class")
SRC = os.path.join(HERE, "..", "..", "RULES", "classes_src")
IDS = ("koldun", "volshebnik", "otstupnik", "mekhanik", "skaut", "reindzher")
BAB = "\u0411\u0411\u0410"             # the head of the column
LEVELS = 20


def table(cid):
    """((bab, fort, ref, will) of the levels 1..20) of the text: a table with bars, or one cell a line."""
    with open(os.path.join(SRC, cid + ".txt"), encoding="utf-8") as f:
        lines = [x.strip() for x in f.read().split("\n")]
    if any(x.startswith("|") and BAB in x for x in lines):
        at = next(i for i, x in enumerate(lines) if x.startswith("|") and BAB in x)
        head = [c.strip() for c in lines[at].strip("|").split("|")]
        rows = [[c.strip() for c in x.strip("|").split("|")] for x in lines[at + 2:at + 2 + LEVELS]]
        k = head.index(BAB)
        assert [int(r[0]) for r in rows] == list(range(1, LEVELS + 1))
        return tuple(tuple(int(re.match(r"[+-]?\d+", c).group(0)) for c in r[k:k + 4]) for r in rows)
    at, out, i = lines.index(BAB), [], 0
    i = at
    for level in range(1, LEVELS + 1):
        while not (lines[i] == str(level) and re.match(r"\+\d+", lines[i + 1]) and all(re.match(r"\+\d+$", x) for x in lines[i + 2:i + 5])):
            i += 1
        out.append(tuple(int(re.match(r"\+\d+", x).group(0)) for x in lines[i + 1:i + 5]))
    return tuple(out)


def grown(cid):
    ch = dispatch(ck.hero(), "set_class", class_id=cid, catalog=ck.CLASSES).state
    return tuple((klass.bab(ck.at(ch, level=n)),) + tuple(klass.save_base(ck.at(ch, level=n), k) for k in ("fort", "ref", "will"))
                 for n in range(1, LEVELS + 1))


for cid in IDS:
    S.case("table-" + cid, "BAB, Fort, Ref, Will of the levels 1..20 as in the text of the class", table(cid))(lambda cid=cid: grown(cid))


@S.case("read", "the tables were really read: the Wizard 1 / 20, the Ranger 1 / 20 (by hand from the texts)",
        ((0, 0, 0, 2), (10, 6, 6, 12), (1, 2, 2, 0), (20, 12, 12, 6)))
def _():
    w, r = table("volshebnik"), table("reindzher")
    return w[0], w[-1], r[0], r[-1]


def refused(ch, command, **params):
    from wp.commands import CommandError
    try:
        dispatch(ch, command, **params)
    except CommandError as e:
        return e.reason
    return "allowed"


def typed(**numbers):
    """A hero of an older version: the class record says the numbers are typed."""
    from dataclasses import replace
    ch = dispatch(ck.hero(), "set_class", class_id="volshebnik", catalog=ck.CLASSES).state
    return replace(ch, class_info=replace(ch.class_info, typed_numbers=True, **numbers))


@S.case("old-hero", "an old hero with a typed BAB 1 and Will 2 keeps them at level 5, also when the class is taken again; one who never typed anything "
        "gets the table when he takes it again (level 5: 2, Will 4)", ((1, 2), (1, 2), (2, 4)))
def _():
    def now(ch):
        ch = ck.at(ch, level=5)
        return klass.bab(ch), klass.save_base(ch, "will")
    again = lambda ch: dispatch(ch, "set_class", class_id="volshebnik", catalog=ck.CLASSES).state      # noqa: E731
    return now(typed(bab=1, will=2)), now(again(typed(bab=1, will=2))), now(again(typed()))


@S.case("own-class", "an own class: high BAB, good Fort at level 4: 4, 2 + 2 = 4, poor saves 1; without a choice the numbers are typed as before; a wrong word is refused",
        ((4, 4, 1, 1), True, "bad_class_progression"))
def _():
    ch = dispatch(ck.hero(), "set_own_class", name="Mine", bab_growth="good", saves={"fort": "good"}).state
    ch = ck.at(ch, level=4)
    plain = dispatch(ck.hero(), "set_own_class", name="Mine").state
    return ((klass.bab(ch),) + tuple(klass.save_base(ch, k) for k in ("fort", "ref", "will")), plain.class_info.typed_numbers,
            refused(ck.hero(), "set_own_class", name="Mine", bab_growth="huge"))


@S.case("sources", "the Sources of the Will name the class: +2 at level 1", [2])
def _():
    ch = dispatch(ck.hero(), "set_class", class_id="volshebnik", catalog=ck.CLASSES).state
    return [r["value"] for r in sources.view(ch, "will")["rows"] if r["id"] == "class"]


@S.case("any-skill", "the skill of the familiar: any skill of the catalog; one the hero does not have comes to his sheet; an unknown word is refused",
        (True, True, "not_found"))
def _():
    from wp.model import ability_choice as ach
    ch = ck.packed(ck.hero(), "volshebnik_1", "volsh_familiar")
    feat = next(f for f in ch.feats if f.choice_kind == "skill")
    wide = "stealth" in [v for v, _w in ach.options(ch, "skill")]
    done = dispatch(ch, "set_ability_choice", fid=feat.fid, value="stealth").state
    return wide, any(s.name == "stealth" for s in done.skills), ck.refused(ch, "set_ability_choice", fid=feat.fid, value="nonsense")


if __name__ == "__main__":
    sys.exit(S.run())
