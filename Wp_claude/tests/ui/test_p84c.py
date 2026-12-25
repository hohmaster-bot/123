"""Package 84 parts 0.5 and 0.6 through the window: the list of a group in parts ("General", then each weapon), a
technique added to a SHIPPED group reaches the character and goes again; the outer circle of the wheels - what comes to
it, "take out" and "return", pages only when the player switched them on; the plate says "Attack".
Run: python Wp_claude/tests/ui/test_p84c.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _p74_kit as kit  # noqa: E402

from wp.app import create as cr  # noqa: E402
from wp.app import radial_ways as rw  # noqa: E402
from wp.model.character import Item  # noqa: E402
from wp.ui.create_dialog import edit_dialog  # noqa: E402

from test_p79ba import hero  # noqa: E402
from test_p83j import index, open_wheel  # noqa: E402

S = Suite("test_p84c")
DAGGER = Item("dg", "Knife", kind="weapon", groups=("contact",), hands=1, damage_medium="1d4", carried=True,
              in_hands=True, wkind="stiletto", source="catalog:stiletto")


def armed_hero(tag):
    s, w = hero(tag)
    r = s.dispatch("add_entry", collection="items", record=DAGGER)
    assert r.ok, r.message
    w.character_changed()
    kit.settle()
    return s, w


def add(w, name, kind=""):
    """The window of the group: "Add" (kind "" = every weapon), the form, "Save"."""
    d = edit_dialog(w, "weapon_groups", "contact")
    box = d.boxes["@maneuvers"]
    form = box.add(kind)
    form.name.setText(name)
    form.accept()
    assert d.save(), d.message.text()
    kit.settle()


def names(s):
    return tuple(sorted(m.name for m in s.character.maneuvers))


@S.case("parts", "general and stiletto techniques of a shipped group: two parts in its window, both on the sheet; one "
        "removed goes", ((True, True, True), ("Cut", "Sweep"), ("Sweep",)))
def _():
    s, w = armed_hero("c-parts")
    s.set_editor_mode(True)
    add(w, "Sweep")
    add(w, "Cut", "stiletto")
    d = edit_dialog(w, "weapon_groups", "contact")
    box = d.boxes["@maneuvers"]
    heads = [head for head, _rows in box.parts()]
    shown = [box.list.item(i).text() for i in range(box.list.count())]
    at = [i for i, x in enumerate(shown) if x[:1] != " "]        # package 87D: the group has techniques of Godbound too
    row = next(i for i, x in enumerate(shown) if "Cut" in x)
    sweep = next(i for i, x in enumerate(shown) if "Sweep" in x)
    head = {i: shown[max(a for a in at if a <= i)] for i in (row, sweep)}
    facts = (len(set(heads)) == len(heads), heads[0] == head[sweep] == w.tr("create.maneuver.general"), head[row] not in ("", heads[0]))
    before = names(s)
    box.list.setCurrentRow(row)
    box.remove()
    assert d.save(), d.message.text()
    return facts, before, names(s)


def with_techniques(tag, count):
    s, w = armed_hero(tag)
    for n in range(count):
        r = s.dispatch("add_maneuver", name="M%02d" % n, required_tags=("contact",))
        assert r.ok, r.message
    w.character_changed()
    kit.settle()
    return s, w


def circle(w):
    """(names of the kinds after the ordinary attack, pages of the wheel; package 87A: the kinds are its inner circle)."""
    m = open_wheel(w)
    out = tuple(x.name for x in m.pages[0][1:]), len(m.pages)
    m.cancel()
    return out


@S.case("circle", "14 techniques (package 87B 8: eight a page, the last cell turns it): aimed and aggressive on the first page; the "
        "marked one comes first; every page is there without a switch", (True, True, "M13", True))
def _():
    s, w = with_techniques("c-circle", 14)
    cells, pages = circle(w)
    aimed, aggressive = w.tr("way.aimed"), w.tr("way.aggressive")
    one = pages == 3 and cells[:2] == (aimed, aggressive)
    s.dispatch("set_favorite", kind="maneuver", oid=next(m.mid for m in s.character.maneuvers if m.name == "M13"), on=True)
    first = circle(w)[0][2]
    return one, len(cells) < geo_most(), first, circle(w)[1] == 3


def geo_most():
    from wp.app import radial
    return radial.MOST


@S.case("out", "taken out of the circle (aimed too): gone, the place is free; returned from the settings", (
        (False, True), True, True))
def _():
    s, w = with_techniques("c-out", 1)
    aimed = w.tr("way.aimed")
    before = circle(w)[0]
    assert w.session_settings("menu_outer_off", key="aimed", name=aimed).ok
    after = circle(w)[0]
    mine = rw.taken_out(s)
    assert w.session_settings("menu_outer_back", key="aimed").ok
    return (aimed in after, aimed in before), mine == (("aimed", aimed),), circle(w)[0] == before


if __name__ == "__main__":
    sys.exit(S.run())
