"""Package 87A2 A6: what an ability promises it carries. "Master of the blade" (volshebnik.txt: "skilled" = level 4, +1 for
every two levels of the wizard) and the list of the shipped entries whose text gives a proficiency, a constant bonus or a
resource while the entry carries nothing. Run: python Wp_claude/tests/model/test_p87a2w.py"""
import glob
import io
import json
import os
import re
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import class_kit as ck  # noqa: E402

from wp.commands import CommandError, dispatch  # noqa: E402
from wp.model import mastery as mst  # noqa: E402
from wp.model.character import Item  # noqa: E402

S = Suite("test_p87a2w")
FID = "volsh_bond_weapon_1"
SWORD, AXE = mst.named_id("sword"), mst.named_id("axe")
DATA = os.path.join(HERE, "..", "..", "..", "wp", "catalog", "data")
CARRY = ("effects", "triggers", "usage", "rerolls", "statuses", "pools", "natural_attacks", "quirks", "numbers", "actives",
         "grants", "maneuvers", "grants_feats", "speed", "choice", "languages", "flags", "metamagic", "granted_maneuvers",
         "type_tags")
# "+N to ...", a proficiency, a constant sense or immunity in the texts of the shipped entries (ru and en)
PROMISE = re.compile("|".join((
    r"\+\d+ (?:to|\u043a) ", "\u0432\u043b\u0430\u0434\u0435\u0435\u0442", "proficien", "Darkvision", "Cannot be", "\\[?Gets the feats",
    "\u0431\u043e\u043d\u0443\u0441\u043d\u043e\u0439",
    "\u0422\u0451\u043c\u043d\u043e\u0435 \u0437\u0440\u0435\u043d\u0438\u0435", "\u041d\u0435\u043b\u044c\u0437\u044f (?:\u0443\u0441\u044b\u043f\u0438\u0442\u044c|\u043e\u0441\u043b\u0435\u043f\u0438\u0442\u044c|\u043e\u0447\u0430\u0440\u043e\u0432\u0430\u0442\u044c)")), re.I)
KNOWN = {"any_stat", "red_sun_sight_azana", "red_sun_sight_mordon",
         "red_sun_sight_reflected", "dragon_sight", "meditation"}


def wizard(level=1):
    ch = ck.hero(level=level)
    items = tuple(Item(iid=i, name=i, kind="weapon", groups=("fencing",), damage_medium="1d6") for i in ("sword", "axe"))
    return ck.take(replace(ch, items=ch.items + items), FID).state


def choose(ch, iid):
    return dispatch(ch, "set_ability_choice", fid=FID, value=iid).state


@S.case("levels", "level 1: 4; level 2: 5; level 6: 7", (4, 5, 7))
def _():
    return tuple(mst.level(choose(wizard(n), "sword"), SWORD) for n in (1, 2, 6))


@S.case("free", "nothing is paid and the bought grades stay 0", (True, 0))
def _():
    ch = wizard()
    new = choose(ch, "sword")
    return new.training == ch.training, mst.node(new, SWORD).weapon.grades


@S.case("other weapon", "another focus: the first weapon is untrained again", (0, 4))
def _():
    ch = choose(choose(wizard(), "sword"), "axe")
    return mst.level(ch, SWORD), mst.level(ch, AXE)


@S.case("gone", "the ability is taken off: no level", 0)
def _():
    ch = choose(wizard(), "sword")
    return mst.level(replace(ch, feats=tuple(f for f in ch.feats if f.fid != FID)), SWORD)


@S.case("not a weapon", "a thing that is no weapon is refused", "refused")
def _():
    try:
        choose(wizard(), "nothing")
    except CommandError:
        return "refused"


@S.case("bare promises", "the shipped entries that promise and carry nothing: exactly the list of the report", [])
def _():
    found = set()
    for kind in ("class_abilities", "race_abilities", "feats"):
        for path in glob.glob(os.path.join(DATA, kind, "*.json")):
            with io.open(path, encoding="utf-8") as f:
                for e in json.load(f)["entries"]:
                    if not any(e.get(k) for k in CARRY) and PROMISE.search(e.get("text") or e.get("description") or ""):
                        found.add(e["id"])
    return sorted(found ^ KNOWN)


if __name__ == "__main__":
    sys.exit(S.run())
