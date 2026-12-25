"""Package 87B B-1.11, 12: the quick panel holds anything and a press uses it; the right click, the drag; the weapon list, the
sets; everything is one step of the undo and costs no actions. Run: python Wp_claude/tests/ui/test_p87b_quick.py"""
import sys

from dataclasses import replace

from _p87_kit import fighter, kit  # noqa: E402  (it puts the paths)
from _runner import Suite  # noqa: E402

from PySide6.QtCore import QEvent, QMimeData, QPoint, QPointF, Qt  # noqa: E402
from PySide6.QtGui import QDropEvent, QMouseEvent  # noqa: E402

from wp.app import quick_cells as qc  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.model.character import Feat, Item  # noqa: E402
from wp.model.maneuver_records import Usage  # noqa: E402
from wp.ui import arms_menu, quick_drag  # noqa: E402

S = Suite("test_p87b_quick")


def panel(w):
    return w.blocks["quick_access"].panel


def put(w, i, kind, oid):
    panel(w).put(i, {"kind": kind, "id": oid, "name": "x"})
    kit.settle()


def one(s, iid):
    return next(x for x in s.character.items if x.iid == iid)


def show(s, w, **fields):
    s.character = replace(s.character, **fields)
    w.character_changed()
    kit.settle()


@S.case("potion", "the healing potion x3 of the catalog: a press takes one, the cell says how many are left; at 0 it is grey and "
                  "the thing stays; one undo gives one back", (["2", "1", "0"], True, 0, 1))
def _():
    s, w, _a, _b = fighter("potion", fight=False)
    assert s.dispatch("catalog_add", kind="items", entry=ui_data.catalog_entry(s, "items", "healing_potion")).ok
    put(w, 0, "item", "healing_potion")
    left = []
    for _n in range(3):
        panel(w).press(0)
        kit.settle()
        left.append(panel(w).cells[0].state.count)
    out = left, panel(w).cells[0].state.dim, one(s, "healing_potion").quantity
    s.undo()
    return out + (one(s, "healing_potion").quantity,)


@S.case("things", "a pile of plain things goes by the piece and its text is shown; one plain thing only shows its text; a wand "
                  "gives a charge", (4, True, 1, True, 2))
def _():
    s, w, _a, _b = fighter("things", fight=False)
    show(s, w, items=s.character.items + (
        Item(iid="bread", name="Bread", quantity=5, text="Eat me"), Item(iid="rope", name="Rope", text="A long rope"),
        Item(iid="wand", name="Wand", usage=Usage(charges_max=3, charges_current=3))))
    for i, iid in enumerate(("bread", "rope", "wand")):
        put(w, i, "item", iid)
    said = []
    for i in range(3):
        w.messages.clear()
        panel(w).press(i)
        kit.settle()
        said.append(" ".join(str(m) for m in w.messages))
    return (one(s, "bread").quantity, "Eat me" in said[0], one(s, "rope").quantity, "A long rope" in said[1],
            one(s, "wand").usage.charges_current)


@S.case("text", "an ability with only a text is in the chooser; its press shows the text and changes nothing", (True, True, 0))
def _():
    s, w, _a, _b = fighter("text", fight=False)
    show(s, w, feats=s.character.feats + (Feat("lore", "Old lore", text="Knows the old songs"),))
    there = "lore" in [r[0] for r in qc.choices(s, w.tr, "ability")]
    put(w, 0, "ability", "lore")
    n = len(s.character.log)
    w.messages.clear()
    panel(w).press(0)
    return there, "Knows the old songs" in " ".join(str(m) for m in w.messages), len(s.character.log) - n


@S.case("search", "the chooser: one search over all kinds; the kind goes with the chosen row", ({"attack", "item"}, "item"))
def _():
    s, w, a, _b = fighter("search", fight=False)
    dlg = panel(w).open_chooser(0)
    dlg.search.setText("Saw")
    kinds = {r[3] for r in dlg.rows}
    dlg.list.setCurrentRow(next(i for i, r in enumerate(dlg.rows) if r[3] == "item"))
    dlg.take()
    kit.settle()
    return kinds & {"attack", "item"}, panel(w).data["layout"][0]["kind"]


@S.case("right-click", "the right button on an ability, a thing, a skill: the first empty cell; an undo takes it out, a redo puts "
                       "it back", (["ability", "item", "skill"], 2, 3))
def _():
    s, w, a, _b = fighter("rclick", fight=False)
    assert s.dispatch("add_own_ability", title="Trick", text="t").ok
    kit.settle()
    tabs = w.blocks["tabs"]
    for tab in ("feats", "inventory", "skills"):
        assert tabs.select(tab) is not False
        kit.settle()
        page = tabs.pages[tab]
        if tab == "inventory":
            s.dispatch("unequip_hands", iid=a.iid)
            kit.settle()
        view = page.table.viewport()
        at = page.table.visualItemRect(page.table.item(0, 0)).center()
        view.roll_menu(at)
        view.roll_actions["quick:0"].trigger()
        kit.settle()
    filled = lambda: [c["kind"] for c in panel(w).data["layout"] if c]
    kinds = filled()
    s.undo()
    kit.settle()
    less = len(filled())
    s.redo()
    kit.settle()
    return kinds, less, len(filled())


def right_click(widget, at):
    """What Windows sends: the event, not the signal and not the function of the menu."""
    from PySide6.QtCore import QEvent
    from PySide6.QtGui import QContextMenuEvent
    from PySide6.QtWidgets import QApplication
    widget.menu_shown = None
    QApplication.sendEvent(widget, QContextMenuEvent(QContextMenuEvent.Mouse, at, widget.mapToGlobal(at)))
    assert QEvent
    kit.settle()
    return widget.menu_shown


@S.case("event", "the real right button (the event of Windows) opens every menu there is: the rows of the tabs and all other "
                 "places", ([], True, ["ability", "item", "skill"]))
def _():
    s, w, a, _b = fighter("event", fight=False)
    assert s.dispatch("add_own_ability", title="Trick", text="t").ok
    s.dispatch("unequip_hands", iid=a.iid)
    kit.settle()
    tabs, silent, seen, kinds = w.blocks["tabs"], [], 0, []
    from PySide6.QtWidgets import QWidget
    for tab in ("feats", "inventory", "skills"):
        assert tabs.select(tab) is not False
        kit.settle()
        page = tabs.pages[tab]
        view, at = page.table.viewport(), page.table.visualItemRect(page.table.item(0, 0)).center()
        got = right_click(view, at) is not None and any(k.startswith("quick:") for k in view.roll_actions)
        kinds.append(quick_drag.page_cells(page, at)[0]["kind"] if got else "silent")
    for x in w.findChildren(QWidget):
        if getattr(x, "roll_menu", None) is not None and x.isVisibleTo(w):
            seen += 1
            silent += [] if right_click(x, x.rect().center()) is not None else [(type(x).__name__, x.objectName())]
    return silent, seen > 5, kinds


@S.case("still", "a pressed row stays under the mouse: nothing above the table comes or goes with the picked row (seen with the real "
                 "mouse: the menu of the potion belonged to the dagger, a tick had pushed the rows down)", ([], True))
def _():
    s, w, a, _b = fighter("still", fight=False)
    from wp.app import ui_data
    assert s.dispatch("add_own_ability", title="Trick", text="t").ok
    assert s.dispatch("catalog_add", kind="items", entry=ui_data.catalog_entry(s, "items", "healing_potion")).ok
    s.new("Still", replace(s.character, items=tuple(replace(i, requirements="Str 13") if i.iid == a.iid else i for i in s.character.items)))
    w.character_changed()
    s.dispatch("unequip_hands", iid=a.iid)
    kit.settle()
    tabs, moved, rows = w.blocks["tabs"], [], 0
    for tab in tabs.tabs:
        if tabs.select(tab) is False or not hasattr(tabs.pages[tab], "table"):
            continue
        table = tabs.pages[tab].table
        table.clearSelection()
        kit.settle()
        top = table.mapTo(w, QPoint(0, 0)).y()
        for r in range(table.rowCount()):
            table.selectRow(r)
            kit.settle()
            rows += 1
            if table.mapTo(w, QPoint(0, 0)).y() != top:
                moved.append((tab, r))
    return moved, rows > 5


@S.case("full", "no empty cell: one more cell", (1, True))
def _():
    s, w, _a, _b = fighter("full", fight=False)
    v = qc.view(s)
    for i in range(v["cells"]):
        put(w, i, "command", "undo")
    quick_drag.put(w, {"kind": "command", "id": "arms", "name": "x"})
    kit.settle()
    now = qc.view(s)
    return now["cells"] - v["cells"], now["layout"][-1]["id"] == "arms"


@S.case("drag", "a drag from the row of an attack onto a cell: the mouse moved far enough starts it, the drop puts it there",
        ("attack", "weapon:saw", 2))
def _():
    s, w, _a, _b = fighter("drag")
    name = w.blocks["combat"].attack_list.widgets[("attack", "weapon:saw")]["button"]
    src, got = name.quick_source, []
    src.start = got.append
    for kind, x, held in ((QEvent.MouseButtonPress, 3, Qt.LeftButton), (QEvent.MouseMove, 60, Qt.LeftButton)):
        src.eventFilter(name, QMouseEvent(kind, QPointF(x, 3), QPointF(x, 3), Qt.LeftButton, held, Qt.NoModifier))
    data = quick_drag.mime(got[0])
    cell = panel(w).cells[2]
    cell.dropEvent(QDropEvent(QPointF(5, 5), Qt.CopyAction, data, Qt.LeftButton, Qt.NoModifier))
    kit.settle()
    lay = panel(w).data["layout"]
    return lay[2]["kind"], lay[2]["id"], next(i for i, c in enumerate(lay) if c)


@S.case("alien", "a drag of something else is not taken", False)
def _():
    data = QMimeData()
    data.setText("hello")
    return quick_drag.read(data) is not None


def hands(s):
    from wp.model import hands as hd
    return {k: v for k, v in hd.sides(s.character).items() if v}


@S.case("arms", "the button: a two-handed thing takes both hands, what was there goes into the bag; no action; one undo; a held "
                "thing is put away by its row", ({"pole": "both"}, 0, 2, {}, {"saw": "right", "knife": "left"}))
def _():
    s, w, _a, _b = fighter("arms")
    show(s, w, items=s.character.items + (Item(iid="pole", name="Pole", kind="weapon", groups=("basic_simple",), hands=2,
                                               damage_medium="1d10"),))
    before, spent = hands(s), s.character.actions_current
    acts = w.blocks["combat"].press("arms")
    acts["item:pole"].trigger()
    kit.settle()
    first, paid = hands(s), (spent or 0) - (s.character.actions_current or 0)
    bag = sum(1 for i in ("saw", "knife") if one(s, i).carried and not one(s, i).in_hands)
    arms_menu.open_menu(w, w.blocks["combat"].run)["item:pole"].trigger()
    kit.settle()
    empty = hands(s)
    s.undo(), s.undo()
    assert hands(s) == before
    return first, paid, bag, empty, before


@S.case("sets", "two weapons remembered; after another thing one press of the cell brings both back, the same hands; forgotten",
        ("Two blades", {"saw": "right", "knife": "left"}, True, 0))
def _():
    s, w, _a, _b = fighter("sets")
    w.answer_text = "Two blades"
    w.blocks["tabs"].select("doll")
    kit.settle()
    w.blocks["tabs"].pages["doll"].keep.click()
    kit.settle()
    one_set = s.character.hand_sets[0]
    show(s, w, items=s.character.items + (Item(iid="pole", name="Pole", kind="weapon", groups=("basic_simple",), hands=2,
                                               damage_medium="1d10"),))
    s.dispatch("arm", iid="pole")
    put(w, 0, "set", one_set.hid)
    panel(w).press(0)
    kit.settle()
    now, lit = hands(s), panel(w).cells[0].state.active
    arms_menu.open_menu(w, w.blocks["combat"].run)["drop:" + one_set.hid].trigger()
    kit.settle()
    return one_set.name, now, lit, len(s.character.hand_sets)


@S.case("set-gone", "a part of the set was sold: the rest is taken with a warning", ({"saw": "right"}, True))
def _():
    s, w, _a, _b = fighter("setgone")
    hid = s.dispatch("keep_hands").info["hid"]
    s.dispatch("remove_item", iid="knife")
    s.dispatch("unequip_hands", iid="saw")
    r = s.dispatch("take_hands", hid=hid)
    return hands(s), "set_missing" in r.info["warnings"]


@S.case("one-hand", "both hands full, one more one-handed weapon: the weapon hand changes, the shield stays",
        {"axe": "right", "wall": "left"})
def _():
    s, w, _a, _b = fighter("onehand", second=False)
    show(s, w, items=s.character.items + (
        Item(iid="wall", name="Wall", kind="shield", hands=1, shield=2, shield_type="light"),
        Item(iid="axe", name="Axe", kind="weapon", groups=("basic_simple",), hands=1, damage_medium="1d6")))
    assert s.dispatch("arm", iid="wall").ok and s.dispatch("arm", iid="axe").ok
    return hands(s)


if __name__ == "__main__":
    sys.exit(S.run())
