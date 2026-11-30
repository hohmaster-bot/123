"""Package 43 P3 (code cleanup, fixes only small and safe): the weapon qualification levels of the weapons catalog meta
(Q135) are read by ONE function, weapons_catalog.qualification_levels(layers): the shipped table, the user file's
entries on top. Before, ui_data, weapons_catalog.load_default and catalog_take_cmds each read it their own way.
Hand numbers: the shipped table gives 12 owner words, the last owner word "Master" = 12 (weapons.md "Levels 0-12"); a user file
meta {"Master": 13, "TestWord": 0} changes that word to 13 and adds one word (13 words).
Run: python Wp_claude/tests/model/test_pkg43c.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.catalog import store as cs  # noqa: E402
from wp.catalog import weapons_catalog as wcat  # noqa: E402
from wp.commands import catalog_take_cmds as ct  # noqa: E402

S = Suite("test_pkg43c")
MASTER = "\u041c\u0430\u0441\u0442\u0435\u0440"   # the owner word of level 12 (Master)
NOVICE = "TestWord"                # a word the user file adds


def shipped():
    return cs.load_shipped("weapons")


def _shipped_only():
    lv = wcat.qualification_levels(cs.Layers(shipped(), cs.Catalog("weapons")))
    return len(lv), lv.get(MASTER), max(lv.values())


def _user_on_top():
    user = cs.Catalog("weapons", meta={"qualification_levels": {MASTER: 13, NOVICE: 0}})
    lv = wcat.qualification_levels(cs.Layers(shipped(), user))
    return len(lv), lv.get(MASTER), lv.get(NOVICE)


def _no_user_layer():
    return wcat.qualification_levels(cs.Layers(shipped(), None)) == ct._levels()


S.case("q-shipped", "Q135: the shipped table, 12 words, Master = 12", (12, 12, 12))(_shipped_only)
S.case("q-user", "the user file's words on top: Master 12 -> 13, one word added", (13, 13, 0))(_user_on_top)
S.case("q-take", "catalog_add without levels reads the same function (shipped table)", True)(_no_user_layer)

if __name__ == "__main__":
    sys.exit(S.run())
