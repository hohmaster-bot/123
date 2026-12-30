"""Package 70 A, B in the window (offscreen; without PySide6 SKIPPED): an ordinary thing without a slot, the checkbox
"Nematerial'nyj", quantity and charges. EXPECTED from RULES/items_tabs.md; every step goes through a button, a checkbox or
a form of the window, never through a command. Run: python Wp_claude/tests/ui/test_p70a.py"""
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
FONTS = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
if os.path.isdir(FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", FONTS)
try:
    from PySide6.QtWidgets import QApplication
except ImportError:
    print("test_p70a: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app.session import Session  # noqa: E402
from wp.core.effects import Effect  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.model.character import Character, Item, Usage  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p70a")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p70a_")
AC1 = (Effect("ac", 1, "deflection"),)
N = [0]
RING = Item("r", "Ring", source="own", weight_l=2, effects_off=AC1)
LAB = Item("lab", "Lab", base_buff=True, consumable=True, quantity=1, effects_off=AC1)
WAND = Item("w", "Wand", slot="neck", source="own", usage=Usage(charges_max=3, charges_current=1, recharge="long_rest"))


def ru(key, **p):
    return i18n.t(key, "ru", **p)


def started(*items, **kw):
    N[0] += 1
    s = Session(os.path.join(TMP, str(N[0]), "c"), os.path.join(TMP, str(N[0]), "s"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    s.new("Hero", Character(items=items, **kw))
    w.resize(1280, 800)
    w.show()
    w.character_changed()
    QAPP.processEvents()
    return s, w


def page(w, tab):
    w.blocks["tabs"].select(tab)
    QAPP.processEvents()
    return w.blocks["tabs"].pages[tab]


def ids(p):
    return [r[0] for r in p.rows]


def pick(p, iid):
    p.select(ids(p).index(iid))
    return p


def cell(p, iid, col):
    return p.table.item(ids(p).index(iid), p.COLS.index(col)).text()


def shown(p):
    return {k for k, b in p.buttons.items() if b.isVisibleTo(p)}


def ac(s):
    return s.view("defense")["modes"]["front"]


def grey(w, p, iid):
    return p.table.item(ids(p).index(iid), 0).foreground().color().name() == w.theme()["colors"]["muted"].lower()


# ---------------------------------------------------------------- A
@S.case("slotless", "a ring without a slot: in the bag, no Equip; To base: 'stored', AC 10; Take from the base: the bag again",
        (["r"], {"to_pouch"}, True, 10, ["r"], []))        # package 101, A9: any thing may go to the unload
def _():
    s, w = started(RING)
    p = pick(page(w, "inventory"), "r")
    first, wear = ids(p), shown(p) & {"equip", "hands", "to_pouch"}
    p.press("to_base")
    b = pick(page(w, "base"), "r")
    stored, front = cell(b, "r", "base_buff") == ru("gear.base_stored"), ac(s)
    b.press("take")
    return first, wear, stored, front, ids(page(w, "inventory")), ids(page(w, "base"))


@S.case("tick-immaterial", "the checkbox in the form of the same ring: it goes to the base by itself, gives +1 AC, weight 0; no Take, no "
        "Equip; unticked: back to the bag, AC 10", (["r"], 11, 0, set(), True, ["r"], 10))
def _():
    s, w = started(RING)
    pick(page(w, "inventory"), "r").press("own_edit")
    w.form_dialog.widgets["base_buff"].setChecked(True)
    w.form_dialog.save()
    b = pick(page(w, "base"), "r")
    got = (ids(b), ac(s), s.view("items")["load"]["carried_l"], shown(b) & {"take", "equip", "hands", "to_bag", "to_pouch"},
           cell(b, "r", "base_buff") == ru("gear.base_bonus"))
    b.press("own_edit")
    w.form_dialog.widgets["base_buff"].setChecked(False)
    w.form_dialog.save()
    return got + (ids(page(w, "inventory")), ac(s))


@S.case("new-thing", "the short form: a plain thing -> the bag; 'used up' -> the unload; 'immaterial' -> the base",
        ("inventory", "pouch", "base"))
def _():
    s, w = started()
    out = []
    for box in (None, "consumable", "immaterial"):
        page(w, "inventory").quick_item("bag")
        d = w.item_dialog
        d.name.setText("Thing %s" % box)
        if box:
            getattr(d, box).setChecked(True)
        d.accept()
        iid = s.character.items[-1].iid
        out.append("+".join(t for t in ("inventory", "pouch", "base") if iid in ids(page(w, t))))
    return tuple(out)


# ---------------------------------------------------------------- B
@S.case("base-quantity", "a base bonus with 1 piece: Use -> 0: grey, 'ran out', AC 10, still on the base, not in the unload; +1 -> 11; "
        "typed 5; the checkbox ticked and typed 0: gone", (11, ("0", True, True, 10, []), (11, "1"), "5", []))
def _():
    s, w = started(LAB)
    b = page(w, "base")
    start = ac(s)
    pick(b, "lab").press("use")
    zero = (cell(b, "lab", "charges"), grey(w, b, "lab"), cell(b, "lab", "base_buff") == ru("gear.base_spent"), ac(s),
            ids(page(w, "pouch")))
    b = page(w, "base")
    pick(b, "lab").press("plus")
    one = ac(s), cell(b, "lab", "charges")
    pick(b, "lab").press("set_charges")
    w.item_dialog.number.setValue(5)
    w.item_dialog.accept()
    five = cell(b, "lab", "charges")
    pick(b, "lab")
    if b.empty_box.isVisibleTo(b):
        b.empty_box.setChecked(True)
    pick(b, "lab").press("set_charges")
    w.item_dialog.number.setValue(0)
    w.item_dialog.accept()
    return start, zero, one, five, ids(b)


@S.case("wand", "a wand 1 / 3: no checkbox 'delete when it runs out'; Use -> 0 / 3: it stays, not grey; the long rest button path gives 3 / 3",
        ("1 / 3", False, "0 / 3", False, "3 / 3"))
def _():
    s, w = started(WAND)
    p = pick(page(w, "inventory"), "w")
    first, box = cell(p, "w", "charges"), p.empty_box.isVisibleTo(p)
    p.press("use")
    zero, dull = cell(p, "w", "charges"), grey(w, p, "w")
    __import__("wp.ui.page_window", fromlist=["x"]).open_page(w, "rest").page.press("long")
    return first, box, zero, dull, cell(page(w, "inventory"), "w", "charges")


@S.case("moment-in-form", "the form of the wand offers the moments in words; 'end of cycle' chosen: the long rest does not bring the "
        "charges back", (True, "cycle_end", 1))
def _():
    s, w = started(WAND)
    pick(page(w, "inventory"), "w").press("own_edit")
    box = w.form_dialog.widgets["usage.recharge"]
    words = {box.itemText(i) for i in range(box.count())}
    want = {"\u041a\u043e\u043d\u0435\u0446 \u0431\u043e\u044f", "\u041a\u043e\u0440\u043e\u0442\u043a\u0438\u0439 \u043e\u0442\u0434\u044b\u0445",
            "\u0414\u043b\u0438\u043d\u043d\u044b\u0439 \u043e\u0442\u0434\u044b\u0445", "\u041a\u043e\u043d\u0435\u0446 \u0446\u0438\u043a\u043b\u0430",
            "\u0422\u043e\u043b\u044c\u043a\u043e \u0432\u0440\u0443\u0447\u043d\u0443\u044e"}
    box.setCurrentIndex(box.findData("cycle_end"))
    w.form_dialog.save()
    __import__("wp.ui.page_window", fromlist=["x"]).open_page(w, "rest").page.press("long")
    u = s.character.item("w").usage
    return want <= words, u.recharge, u.charges_current


if __name__ == "__main__":
    code = S.run()
    shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(code)
