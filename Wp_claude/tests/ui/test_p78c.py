"""Package 78 C6 (sharing items, the whole way through the window): two players with empty data folders. Player 1 makes
an own weapon group and an own status in the catalogs, then the saw-sword in "Inventory" (group, damage part, the status
of use) and presses "Copy the code"; player 2 presses "Paste a code..." there, puts it into the bag and uses it.
Also a long code: the warning and "Save to a file", the paste from that file. See model/test_pkg78c.
Run: python Wp_claude/tests/ui/test_p78c.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _p74_kit as kit  # noqa: E402

from test_p78b import group_id, new_entry, window  # noqa: E402

from wp.catalog import store as cs  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model.character import Item  # noqa: E402

S = Suite("test_p78c")
SAWS = "\u041f\u0438\u043b\u044b"                                           # "Saws"
RAGE = "\u042f\u0440\u043e\u0441\u0442\u044c \u043f\u0438\u043b\u044b"     # "Rage of the saw"
SWORD = "\u041c\u0435\u0447-\u043f\u0438\u043b\u0430"                       # "Saw-sword"
CAME = "\u0412\u043c\u0435\u0441\u0442\u0435 \u0441 \u043d\u0438\u043c"     # "Came along with it"


def inventory(w):
    w.blocks["tabs"].select("inventory")
    kit.settle()
    return w.blocks["tabs"].pages["inventory"]


def pick(page, iid):
    page.table.selectRow(page.rows.index((iid,)))
    kit.settle()


def status_id(s, name):
    return next(e["id"] for e, _l in cs.merged(s.catalog("statuses")) if e["name"] == name)


def make_saw(tag):
    """Player 1: the saw-sword, all of it through the windows."""
    s, w = window(tag)
    new_entry(s, w, "weapon_groups", {"name": SAWS, "scale": "2", "difficulty": "1"})
    new_entry(s, w, "statuses", {"name": RAGE, "duration": "end_of_combat"},
              [("one_shot", [{"resource": "temp_hp", "amount": "5"}])])
    s.set_editor_mode(True)
    page = inventory(w)
    d = page.page_act("new_item")
    d.name.setText(SWORD)
    d.accept()
    kit.settle()
    iid = next(i.iid for i in s.character.items if i.name == SWORD)
    pick(page, iid)
    f = page.act("own_edit")
    box = f.widgets["on_use_status"]
    assert RAGE in [box.itemText(i) for i in range(box.count())], "the status of use is chosen by its name"
    for key, value in (("kind", "weapon"), ("hands", "1"), ("damage_medium", "1d8"), ("damage_small", "1d6"),
                       ("on_use_status", status_id(s, RAGE)), ("quantity", "2"), ("consumable", True)):
        f.set_text(key, value)
    f.widgets["groups"].add_row({"group": group_id(s, SAWS)})
    f.widgets["damage_parts"].add_row({"dice_count": "1", "die_size": "6", "damage_type": "fire"})
    assert f.save(), f.message.text()
    s.set_editor_mode(False)
    kit.settle()
    return s, w, iid


def numbers(it):
    return (it.name, it.kind, it.hands, it.damage_medium, it.damage_small,
            tuple((p.dice_count, p.die_size, p.damage_type) for p in it.damage_parts), it.consumable, it.quantity)


@S.case("saw", "C6: the code of the saw made in Inventory gives player 2 the same numbers and Russian names; the message "
        "names what came along; use starts the status (temporary HP 5)", (True, True, True, True, True, 5, 1))
def _():
    s, w, iid = make_saw("saw1")
    page = inventory(w)
    pick(page, iid)
    code = page.act("copy_code")
    s2, w2 = window("saw2")
    page2 = inventory(w2)
    w2.answer_text, w2.answer = code, True
    r = page2.act("paste_code")
    assert r.ok, (r.reason, r.params)
    kit.settle()
    asked = next(m for m in w2.messages if SWORD in m and CAME in m)
    got = next(i for i in s2.character.items if i.name == SWORD)
    group = next(e["name"] for e, _l in cs.merged(s2.catalog("weapon_groups")) if e["id"] == got.groups[0])
    page2 = inventory(w2)
    pick(page2, got.iid)
    page2.act("use")
    kit.settle()
    st = next(x for x in s2.character.statuses if x.sid == s2.character.item(got.iid).on_use_status)
    return (numbers(got) == numbers(s.character.item(iid)), SAWS in asked and RAGE in asked, group == SAWS,
            st.name == RAGE, st.active, dv.temp_hp_total(s2.character), s2.character.item(got.iid).quantity)


@S.case("card", "C3: \"Copy the code\" is on the item card in play mode, for a plain thing too", (True, True))
def _():
    s, w = window("card")
    page = inventory(w)
    d = page.page_act("new_item")
    d.name.setText("Rope")
    d.accept()
    kit.settle()
    iid = next(i.iid for i in s.character.items if i.name == "Rope")
    pick(page, iid)
    card = page.open_card(s.character.item(iid))
    has = "copy_code" in card.buttons
    code = card.press("copy_code")
    return has, str(code).startswith("WFC1:")


@S.case("long", "C4: a code longer than 1900 signs: the warning, \"Save to a file\", the paste from the file",
        (True, True, True, True))
def _():
    s, w = window("long1")
    text = " ".join("%d" % (i * 7919 % 100003) for i in range(900))       # does not compress away
    assert s.dispatch("add_entry", collection="items", record=Item("scroll", "Scroll", text=text, source="own")).ok
    w.character_changed()
    page = inventory(w)
    iid = next(i.iid for i in s.character.items if i.name == "Scroll")
    pick(page, iid)
    code = page.act("copy_code")
    dlg = w.code_dialog
    path = os.path.join(kit.TMP, "long1", "scroll.txt")
    w.answer_path = path
    dlg.save_button.click()
    kit.settle()
    s2, w2 = window("long2")
    page2 = inventory(w2)
    w2.answer_text, w2.answer_path, w2.answer_code_file, w2.answer = "", path, True, True
    r = page2.act("paste_code")
    got = next((i for i in s2.character.items if i.name == "Scroll"), None)
    return len(code) > 1900, os.path.exists(path), r is not None and r.ok, got is not None and got.text == text


if __name__ == "__main__":
    sys.exit(S.run())
