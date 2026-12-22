"""Package 79 part 0: the data sources tab of "About" (Q522), the mastery level of a weapon as a list of names in the
item and catalog forms (Q523), the characters window opens with a row selected (0.5), empty tables of the big tabs are
hidden (0.6). Run: python Wp_claude/tests/ui/test_p79a.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _p74_kit as kit  # noqa: E402

from wp.app import about, forms  # noqa: E402
from wp.ui.characters_dialog import open_characters  # noqa: E402
from wp.ui.form_dialog import open_form  # noqa: E402

import test_p78b as p78  # noqa: E402

S = Suite("test_p79a")
NOT_SOLD = "\u043d\u0435 \u043f\u0440\u043e\u0434\u0430\u0451\u0442\u0441\u044f"
NOT_NEEDED = "\u041d\u0435 \u043d\u0443\u0436\u0435\u043d"
SKILLED = p78.SKILLED
NOTHING_SELECTED = ""


@S.case("about-data", "the first tab is the data sources (our words, the 15 books); the license text is untouched", True)
def _():
    s, w = p78.window("about")
    w.actions["about"].trigger()
    d = w.about_dialog
    first = d.tabs.tabText(0)
    text = d.texts["data"].toPlainText()
    books = ("Advanced Race Guide", "Sword of Air", "Rappan Athuk", "PFS S3-09", "Faiths Of Purity")
    ogl = about.read("OGL.txt")
    return (first == w.tr("about.tab.data") and NOT_SOLD in text and "Spells DB" in text and
            "github.com/SoongJr/spellcards-latex" in text and all(b in text for b in books) and
            "Spells DB" not in ogl and NOT_SOLD not in ogl)


def own_weapon(s, w):
    """The player's own weapon made in the Inventory tab: the short form, then the full form (editor mode)."""
    assert s.dispatch("add_own_item", name="Own blade", slot="hands").ok
    iid = s.character.items[-1].iid
    w.blocks["tabs"].select("inventory")
    kit.settle()
    s.set_editor_mode(True)
    page = w.blocks["tabs"].pages["inventory"]
    d = page.edit_item(s.character.item(iid))
    levels = [d.widgets["required_level"].itemText(i) for i in range(d.widgets["required_level"].count())]
    saws = p78.group_id(s, p78.SAWS)
    d.set_text("kind", "weapon")
    d.set_text("hands", "1")
    d.set_text("damage_medium", "1d8")
    d.widgets["groups"].add_row({"group": saws})
    d.set_text("required_level", "4")
    assert d.save(), d.message.text()
    s.set_editor_mode(False)
    return iid, levels


@S.case("own-weapon", "an own weapon made in the Inventory with the level Skilled: -4 without mastery, the form names the "
        "levels", (True, True, 4, True))
def _():
    s, w = p78.window("ownweapon")
    p78.new_entry(s, w, "weapon_groups", {"name": p78.SAWS, "scale": "2", "difficulty": "1"})
    iid, levels = own_weapon(s, w)
    assert s.dispatch("equip_hands", iid=iid).ok
    kit.settle()
    _hit, _text, tip = p78.row(w, iid)
    d = w.blocks["tabs"].pages["inventory"].edit_item(s.character.item(iid))      # "Change own": the short form
    shown = d.widgets["required_level"].currentText()
    return (NOT_NEEDED == levels[0] and SKILLED in levels, p78.NOT_QUALIFIED in tip,
            s.character.item(iid).required_level, shown == SKILLED)


@S.case("catalog-weapon", "the catalog form of a weapon shows the same list (the card's word as the level); no second field",
        (True, False, "4", True))
def _():
    s, w = p78.window("catalog")
    s.set_editor_mode(True)
    d = open_form(w, "catalog:weapons", "unarmed_combat")
    box = d.widgets["required_level"]
    names = [box.itemText(i) for i in range(box.count())]
    changed = forms.plan(s, "catalog:weapons", d.raws(), "unarmed_combat", getattr(d, "path", ""))
    return SKILLED in names, "qualification" in d.widgets, box.currentData(), changed == []


@S.case("characters", "opened: the open character is selected and the buttons work; the dialog of a second character too",
        (True, True, True))
def _():
    s, w = p78.window("chars")
    s.save()
    w.set_setting("language", "ru")
    w.quiet = False
    d = open_characters(w)
    kit.settle()
    name, enabled = d.name(), all(b.isEnabled() for b in d.buttons.values())
    d.close()
    w.quiet = True
    d.table.clearSelection()
    d.show()
    kit.settle()
    return name == s.name, enabled, d.name() == s.name


@S.case("training-empty", "nothing to qualify: no qualification table, line or button; with one item all three", (True, True))
def _():
    s, w = p78.window("train")
    page = p78.training(w)
    empty = not page.table.isVisibleTo(page) and not page.buttons["qualify"].isVisibleTo(page) and not page.empty.isVisibleTo(page)
    assert s.dispatch("add_own_item", name="Charm", slot="hands").ok
    iid = s.character.items[-1].iid
    s.set_editor_mode(True)
    s.dispatch("edit_entry", collection="items", oid=iid, qualification_n=2)
    s.set_editor_mode(False)
    kit.settle()
    page = p78.training(w)
    full = (page.table.isVisibleTo(page) and page.buttons["qualify"].isVisibleTo(page) and
            page.table.rowCount() == 1 and page.table.height() < 100)
    return empty, full


@S.case("training-six-rows", "eight qualification items: the table is six rows tall and scrolls", (True, True))
def _():
    s, w = p78.window("train6")
    s.set_editor_mode(True)
    for n in range(8):
        s.dispatch("add_own_item", name="Charm %d" % n, slot="hands")
        s.dispatch("edit_entry", collection="items", oid=s.character.items[-1].iid, qualification_n=1)
    s.set_editor_mode(False)
    kit.settle()
    page = p78.training(w)
    t = page.table
    rows = sum(t.rowHeight(i) for i in range(6))
    return (rows < t.height() < rows + t.rowHeight(0) + t.horizontalHeader().height(),
            t.verticalScrollBar().maximum() > 0)


if __name__ == "__main__":
    sys.exit(S.run())
