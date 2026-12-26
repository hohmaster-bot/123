"""Package 93 stage 1: the classes belong to all rule sets; the Rejndzher casts by its ability of level 4: slots outside
Godbound, mana in Godbound. Numbers by hand from the package: circle c gets (mod - c) // 4 + 1 bonus slots if mod >= c.
Run: python Wp_claude/tests/model/test_p93_slots.py"""
import os
import re
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import ui_data  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.catalog import store  # noqa: E402
from wp.model import classes as klass  # noqa: E402
from wp.model import class_view  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import races  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402
from wp.storage import entry_fill  # noqa: E402

S = Suite("test_p93_slots")
TMP = tempfile.mkdtemp(prefix="wp_p93_")
KIT = {e["id"]: e for e in store.load_shipped("class_abilities").entries if e.get("class") == "reindzher"}
KLASS = next(e for e in store.load_shipped("classes").entries if e["id"] == "reindzher")
N = [0]


def do(s, name, **kw):
    r = s.dispatch(name, **kw)
    assert r.ok, (name, r.reason, r.params)


def hero(level, wis, rules="ranniag", ability=True):
    N[0] += 1
    s = Session(os.path.join(TMP, str(N[0]), "characters"), os.path.join(TMP, str(N[0]), "settings"))
    s.new("Ranger")
    do(s, "catalog_add", **ui_data.take_params(s, "mechanics", rules))
    do(s, "set_class", class_id="reindzher")
    s.set_editor_mode(True)
    ch = replace(s.character, level=level, abilities=dict(s.character.abilities, wis=replace(s.character.abilities["wis"], base=wis)))
    if ability:
        ch = races.take_ability(ch, "", KIT["reind_spells"], source="class:reindzher")
    s.character = ch
    return s


def pools(s):
    return {c: (p.current, p.max) for c, p in dv.slot_pools(s.character).items()}


@S.case("table", "the slot table of the ability is the table of the class text, word for word, levels 1-20", True)
def _():
    path = os.path.join(HERE, "..", "..", "RULES", "classes_src", "reindzher.txt")
    with open(path, encoding="utf-8") as f:
        rows = re.findall(r"^\| (\d+) \| ([-0-9]+) \| ([-0-9]+) \| ([-0-9]+) \| ([-0-9]+) \|\s*$", f.read(), re.M)
    text = [[-1 if x == "-" else int(x) for x in r[1:]] for r in rows]
    return len(rows) == 20 and [list(r) for r in KIT["reind_spells"]["slot_table"]] == text and list(KIT["reind_spells"]["mana_table"]) == list(KLASS["mana_table"])


@S.case("examples", "the examples of the package: level and Wisdom give these slots",
        ({}, {1: (1, 1)}, {1: (1, 1)}, {1: (2, 2)}, {1: (2, 2), 2: (1, 1)}, {1: (0, 0)}))
def _():
    return tuple(pools(hero(lv, w)) for lv, w in ((3, 14), (4, 14), (5, 10), (6, 14), (7, 14), (4, 10)))


@S.case("warning", "a Wisdom below 10 + circle warns, never blocks",
        ([("spell_stat_low.wis", 11)], [], True))
def _():
    low = [w for w in class_view.warnings(hero(5, 10).character) if w[0].startswith("spell_stat_low")]
    fine = [w for w in class_view.warnings(hero(5, 14).character) if w[0].startswith("spell_stat_low")]
    return low, fine, klass.low_stat(hero(5, 10).character, 0) == ()


@S.case("nothing", "without the ability there are no slots and no mana, in any rule set", (({}, 0), ({}, 0), ({}, 0)))
def _():
    out = []
    for rules in ("classic", "ranniag", "godbound"):
        s = hero(6, 14, rules, ability=False)
        out.append((pools(s), klass.mana(s.character)))
    return tuple(out)


@S.case("switch", "Godbound: the mana of the class table and no slots; back: the slots, what was spent stays spent",
        (({}, 3), ({1: (1, 2)}, 0), ({}, 3), ({1: (1, 2)}, 0)))
def _():
    s = hero(6, 14, "godbound")
    out = [(pools(s), klass.mana(s.character))]
    do(s, "catalog_add", **ui_data.take_params(s, "mechanics", "ranniag"))
    do(s, "cast_spell", circle=1)
    out.append((pools(s), klass.mana(s.character)))
    for rules in ("godbound", "ranniag"):
        do(s, "catalog_add", **ui_data.take_params(s, "mechanics", rules))
        out.append((pools(s), klass.mana(s.character)))
    return tuple(out)


@S.case("rest", "a slot is paid, a long rest fills it, one undo takes the cast back", ({1: (1, 2)}, {1: (2, 2)}, {}, {1: (2, 2)}))
def _():
    s = hero(6, 14)
    do(s, "cast_spell", circle=1)
    spent = pools(s)
    do(s, "long_rest")
    full, left = pools(s), dict(s.character.slots_spent)
    do(s, "cast_spell", circle=1)
    s.undo()
    return spent, full, left, pools(s)


@S.case("typed", "a number typed by hand wins over the table", {1: (5, 5)})
def _():
    s = hero(6, 14)
    do(s, "set_slots", circle=1, value=5)
    do(s, "long_rest")
    return pools(s)


@S.case("saved", "the spent slots and the table live in the file", ({1: (1, 2)}, True))
def _():
    s = hero(6, 14)
    do(s, "cast_spell", circle=1)
    path = os.path.join(TMP, "saved.json")
    cio.save(s.character, path)
    back = cio.load(path)
    return {c: (p.current, p.max) for c, p in dv.slot_pools(back).items()}, back.feats[-1].magic == s.character.feats[-1].magic


@S.case("old", "a Ranger of 2026.12.26.2 learns the table: the class record loses its own mana, the ability brings the tables",
        ("slots", 0, {1: (2, 2)}, 3))
def _():
    s = hero(6, 14, ability=False)
    ch = races.take_ability(s.character, "", {k: v for k, v in KIT["reind_spells"].items() if not k.endswith("_table")},
                            source="class:reindzher")
    ch = replace(ch, class_info=replace(ch.class_info, caster="mana", mana_table=tuple(KLASS["mana_table"])))
    new = entry_fill.fill(ch, "2026.12.26.2")
    s.character = new
    ranniag = pools(s)
    do(s, "catalog_add", **ui_data.take_params(s, "mechanics", "godbound"))
    return new.class_info.caster, len(new.class_info.mana_table), ranniag, klass.mana(s.character)


if __name__ == "__main__":
    sys.exit(S.run())
