"""Package 77 B (the bugs the check found, through the window): a weapon bought and taken in the hands attacks at once and a new attack
record is made with it; the words of every list of the catalog forms; the entries of a pack; a table button without a picked row says so; a
Ctrl+Alt key that types a sign warns. See model/test_pkg77b."""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _p74_kit as kit  # noqa: E402
from _p75_kit import lite, ru, settle  # noqa: E402

from wp.model.character import Drive, Item  # noqa: E402
from wp.ui import records_dialog as rd  # noqa: E402
from wp.ui.effect_dialog import open_effects  # noqa: E402
from wp.ui.form_dialog import open_form  # noqa: E402
from wp.ui.form_table import TableField  # noqa: E402
from PySide6.QtWidgets import QComboBox  # noqa: E402

S = Suite("test_p77b")
SWORD = Item("sword77", "Sword 77", kind="weapon", hands=1, groups=("basic_simple",), in_hands=True)
NAMES = ("name_en", "school")                                   # spell schools stay English (Q445)


@S.case("weapon", "a sword in the hand without a record: its row is in the list of the attacks; the records window offers the sword for a "
        "new attack and shows the record by the name of the sword and of its group", (True, True, "sword77", True))
def _():
    s, w, _p = kit.hero("weapon")
    s.dispatch("add_entry", collection="items", record=SWORD)
    settle()
    row = ("attack", "weapon:sword77") in w.blocks["combat"].attack_list.widgets
    s.set_editor_mode(True)
    dlg = rd.open_records(w)
    dlg.kind.setCurrentIndex(dlg.kind.findData("attacks"))
    offered = dlg.weapon.findData("sword77") >= 0
    dlg.weapon.setCurrentIndex(dlg.weapon.findData("sword77"))
    dlg.act("add")
    settle()
    texts = [dlg.list.item(i).text() for i in range(dlg.list.count())]
    return row, offered, s.character.attacks[-1].item, any(t.startswith("Sword 77 (") and "basic_simple" not in t for t in texts)


def lists(dlg):
    out = [(k, w) for k, w in dlg.widgets.items() if isinstance(w, QComboBox)]
    for k, t in dlg.widgets.items():
        if isinstance(t, TableField):
            if not t.table.rowCount():
                t.add_row()
            out += [(k, t.table.cellWidget(0, c)) for c in range(t.table.columnCount()) if isinstance(t.table.cellWidget(0, c), QComboBox)]
    return out


@S.case("words", "a new entry of every catalog kind: no list shows an id (its data is not its text)", [])
def _():
    s, w, _p = kit.hero("words")
    s.set_editor_mode(True)
    bad = []
    for kind in ("items", "weapons", "statuses", "feats", "class_abilities", "race_abilities", "classes", "packs", "spells"):
        d = open_form(w, "catalog:" + kind, "")
        bad += [(kind, k, b.itemData(i)) for k, b in lists(d) if k not in NAMES for i in range(b.count())
                if b.itemData(i) and b.itemText(i) == b.itemData(i) and not str(b.itemData(i)).isdigit()]
        d.close()
    return bad


@S.case("effect", "the effect editor opened from the second of two abilities stands on that one, not on the first of the list; the targets are in "
        "the list before a search, the abilities by name; a choice by its words saves the target into it", (True, True, ["save:will"], 0))
def _():
    s, w, _p = kit.hero("effect")
    s.set_editor_mode(True)
    assert s.dispatch("add_own_ability", title="Calm").ok and s.dispatch("add_own_ability", title="Anger").ok
    first, second = (f.fid for f in s.character.feats[-2:])
    d = open_effects(w, None, "feats", second)
    here = tuple(d.carrier.currentData()) == ("feats", second)
    words = [d.target.itemText(i) for i in range(d.target.count())]
    d.target.setEditText(next(t for i, t in d.offers if i == "save:will"))
    d.value.setText("1")
    d.act("add")
    by = {f.fid: f.effects for f in s.character.feats}
    return here, ru("stat.str") in words, [e.target for e in by[second]], len(by[first])


@S.case("no-row", "a button of a table with nothing picked: the message asks to pick a row", True)
def _():
    s, w, _p = kit.hero("norow")
    s.dispatch("add_entry", collection="drives", record=Drive("d77", "Drive 77"))
    tabs = w.blocks["tabs"]
    tabs.select("drives")
    settle()
    page = tabs.pages["drives"]
    page.table.setCurrentCell(-1, -1)
    page.press("up")
    return tabs.message.text() == ru("tabs_page.pick_row")


@S.case("altgr", "the table of the keys: a Ctrl+Alt key that types a sign on the layout of this Windows warns with the sign, a Ctrl+Shift one "
        "does not", (True, False))
def _():
    _s, _w, m = lite("altgr")
    m.hotkeys.types = lambda key: "@" if key.startswith("Ctrl+Alt") else ""
    row = m.settings("keys").page.keys.rows["cell:1:2"]
    row.show_state()
    quiet = "@" in row.note.text()
    row.choose("Ctrl+Alt+2")
    row.show_state()
    return "@" in row.note.text(), quiet


if __name__ == "__main__":
    code = S.run()
    shutil.rmtree(kit.TMP, ignore_errors=True)
    sys.exit(code)
