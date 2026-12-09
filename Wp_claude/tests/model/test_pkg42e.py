"""Package 42 P5: the Spells tab rows (the taken spells grouped by circle; upgrades shown), Remove / Edit of a spell
(editor mode; undo), and the generic field filters of the catalog window (catalog_schemas.json "filters": spells by
circle and class). A small test file (user entries) + the 2 shipped samples (Light circle 0, Fire dart circle 2):
Magic missile 1 (wizard, sorcerer), Shield 1 (wizard), Cure 1 (cleric), Fireball 3 (wizard), Bless 1 (cleric,
paladin). By hand: circle 1 + wizard -> Magic missile, Shield = 2; circle 1 -> 4; wizard -> 3; all spells 7.
Run: python Wp_claude/tests/model/test_pkg42e.py"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import forms  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.ui import tab_logic as tl  # noqa: E402

S = Suite("test_pkg42e")
TMP = tempfile.mkdtemp(prefix="wp_p42e_")
TEST_SPELLS = (("Magic missile", 1, ["wizard", "sorcerer"]), ("Shield", 1, ["wizard"]), ("Cure", 1, ["cleric"]),
               ("Fireball", 3, ["wizard"]), ("Bless", 1, ["cleric", "paladin"]))


def session(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    s.new("Hero", Character(training=2000))
    return s


def with_test_file(tag):
    s = session(tag)
    for name, circle, classes in TEST_SPELLS:
        s.catalog_command("spells", "catalog_add_entry", fields={"name": name, "circle": circle, "classes": classes,
                                                                  "description": name + " text"})
    return s


SOURCES = ("core", "user")             # package 53: the samples + the test file (the classic spells have their label)


def count(s, **fields):
    return sum(len(ui_data.catalog_index(s, src, "spells", fields=fields)["rows"]) for src in SOURCES)


def values(s, field):
    return tuple(sorted({v for src in SOURCES for v in ui_data.catalog_index(s, src, "spells")["field_values"][field]}))


def _filters():
    s = with_test_file("filters")
    return (count(s, circle="1", classes="wizard"), count(s, circle="1"), count(s, classes="wizard"), count(s),
            values(s, "circle"), values(s, "classes"), count(s, circle="9"))


S.case("filters", "circle 1 + wizard -> 2; circle 1 -> 4; wizard -> 3; all 7; the values found: circles 0 1 2 3, "
       "classes cleric paladin sorcerer wizard; circle 9 -> 0",
       (2, 4, 3, 7, ("0", "1", "2", "3"), ("cleric", "paladin", "sorcerer", "wizard"), 0))(_filters)


def _other_kinds():
    s = session("kinds")
    ix = ui_data.catalog_index(s, "", "feats")
    return ix["field_values"], len(ix["rows"]) == len(ui_data.catalog_index(s, "", "feats", fields={})["rows"])


# package 46 P3: a kind without its own filters gets the default ones (catalog_filters.json: module, the module list)
S.case("kinds", "a kind without its own filters: the default module filter (the module list), the rows unchanged",
       ({"module": ("classic", "psionics", "godbound", "ranniag")}, True))(_other_kinds)


def _rows():
    s = session("rows")
    s.dispatch("learn_spell", name="Bolt", circle=2)
    s.dispatch("learn_spell", name="Spark", circle=0)
    s.dispatch("catalog_add", **ui_data.take_params(s, "spells", "fire_dart"))
    s.dispatch("buy_spell_upgrade", spid="bolt", name="Range")
    rows = tl.spell_rows(s.character.spells)
    return [(r[0], r[1], r[4]) for r in rows]


S.case("rows", "the tab rows by circle: circle 0 (Spark), circle 2 (Bolt with its upgrade Range 1 slot, Fire dart)",
       [("", 0, ()), ("spark", 0, ()), ("", 2, ()), ("bolt", 2, (("Range", 1),)), ("fire_dart", 2, ())])(_rows)


def _remove():
    s = session("remove")
    s.dispatch("learn_spell", name="Bolt", circle=2)
    off = s.dispatch("remove_taken", collection="spells", oid="bolt")
    s.set_editor_mode(True)
    r = s.dispatch("remove_taken", collection="spells", oid="bolt")
    gone = [x.spid for x in s.character.spells]
    s.undo()
    return off.reason, r.ok, gone, [x.spid for x in s.character.spells], s.character.training


S.case("remove", "Remove a spell: refused outside the editor mode; removed in it (no refund: 1940); undo -> back",
       ("editor_mode_needed", True, [], ["bolt"], 1940))(_remove)


def _edit():
    s = session("edit")
    s.dispatch("learn_spell", name="Bolt", circle=2)
    forms.apply(s, "spells", {"text": "A bolt of light", "classes": "wizard, cleric", "circle": "3"}, "bolt")
    sp = s.character.spells[0]
    out = (sp.text, sp.classes, sp.circle)
    s.undo()
    return out, s.character.spells[0].circle


S.case("edit", "the spell form: text, classes (a list), circle 2 -> 3; undo -> 2",
       (("A bolt of light", ("wizard", "cleric"), 3), 2))(_edit)

if __name__ == "__main__":
    sys.exit(S.run())
