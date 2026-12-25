"""Package 90: what stood still under the random mouse. A thing is counted / read ONCE for one opening, not again for every line:
the catalog of the statuses for the list of a quick cell (it was read 237 times), the rows of the attacks for the wheel (10 times).
Run: python Wp_claude/tests/ui/test_p90_once.py"""
import io
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "live"))
import _p74_kit as kit  # noqa: E402
from _runner import Suite  # noqa: E402
import p90_heroes  # noqa: E402
from test_p79be import strong  # noqa: E402

from wp.app import attack_rows as ar  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.ui.quick_chooser import QuickChooser  # noqa: E402

S = Suite("test_p90_once")


def world(tag, hid):
    s, w = strong(tag)
    s.new("H", p90_heroes.build(hid))
    w.character_changed()
    kit.settle()
    return s, w


@S.case("list", "the list of a quick cell opened twice reads no catalog file twice", True)
def _():
    s, w = world("list", "witch")
    read, real = [], cs.load
    cs._SHIPPED.clear()
    cs.load = lambda path: read.append(path) or real(path)
    try:
        for _i in range(2):
            QuickChooser(w, s, w.tr).close()
    finally:
        cs.load = real
    return len(read) > 0 and len(read) == len(set(read))


@S.case("rows", "the rows of the attacks: asked five times, counted once; a row handed out may be changed without harm", (1, True))
def _():
    s, _w = world("rows", "renegade")
    done, real = [], ar.attack_rows
    ar.attack_rows = lambda ch, *a: done.append(1) or real(ch, *a)
    from wp.model import cache
    cache.clear()
    try:
        got = [ar.rows(s) for _i in range(5)]
        got[0][0]["name"] = "spoiled"
        clean = ar.rows(s)[0]["name"] != "spoiled"
    finally:
        ar.attack_rows = real
        cache.clear()
    return len(done), clean


@S.case("demo", "the demo hero: the window is drawn at the end, not after each step; it shows the hero, and listens again", (True, True, True))
def _():
    s, w = world("demo", "witch")
    b = w.blocks["tabs"]
    done, real = [], b.refresh
    b.refresh = lambda *a: done.append(1) or real(*a)
    w.files.new_demo()
    few, awake = len(done) <= 3, not w.asleep
    n = len(done)
    s.dispatch("set_character_name", name="Zed")
    return few, awake, len(done) > n and "Zed" in w.windowTitle()


@S.case("closed", "a closed window does not stay in the memory: opened ten times = one window of its kind is left; its answer can be read "
        "until the next one opens", (1, True))
def _():
    from PySide6.QtWidgets import QApplication
    from wp.ui.effect_dialog import EffectDialog, open_effects
    s, w = world("closed", "witch")
    for _i in range(10):
        d = open_effects(w, None, "items", s.character.items[0].iid)
        d.show()
        d.close()
        kit.settle()
    left = [x for x in QApplication.allWidgets() if isinstance(x, EffectDialog)]
    return len(left), left == [d] and bool(d.windowTitle() is not None)


@S.case("look", "the look file is read once for many numbers", True)
def _():
    from wp.theme import qss
    first = qss.load_shell()
    return qss.load_shell() is first


@S.case("changed file", "a catalog file that changed is read again", (1, 2))
def _():
    was = cs.SHIPPED_DIR
    with tempfile.TemporaryDirectory() as d:
        cs.SHIPPED_DIR = d

        def put(*ids):
            with io.open(os.path.join(d, "feats.json"), "w", encoding="utf-8") as f:
                json.dump({"kind": "feats", "format": 1, "entries": [{"id": i, "name": i} for i in ids]}, f)
            return len(cs.load_shipped("feats").entries)
        try:
            return put("a"), put("a", "b")
        finally:
            cs.SHIPPED_DIR = was


def shop(w, kind):
    """The creation window at the catalog of a kind of things."""
    from PySide6.QtWidgets import QComboBox, QLabel
    from wp.app import creation_view as cv
    from test_p82_ui import creation
    win = creation(w, "Zed")
    at = cv.STEPS.index("things")
    win.go(at)
    kit.settle()
    box = next(b for b in win.pages[at].findChildren(QComboBox) if b.findData(kind) >= 0)
    box.setCurrentIndex(box.findData(kind))
    box.activated.emit(box.currentIndex())
    kit.settle()
    page = win.pages[at]
    return win, page.list.count(), sum(1 for x in page.findChildren(QLabel) if x.pixmap() is not None and not x.pixmap().isNull())


@S.case("shop", "the catalog of the creation window: weapons, armor and shields, items are all listed; armor has the square of its "
        "weight (the list of the armor was an error and empty)", (True, True, True, True))
def _():
    _s, w = world("shop", "empty")
    out, marks = [], 0
    for kind in ("weapons", "armor_shields", "items"):
        win, rows, pictures = shop(w, kind)
        out.append(rows > 5)
        marks = pictures if kind == "armor_shields" else marks
        win.close()
        kit.settle()
    return tuple(out) + (marks > 5,)


@S.case("nothing to copy", "the race that copies an ability, in a rule set where the list is empty: the words, no button that fails", (True, 0))
def _():
    from PySide6.QtWidgets import QLabel, QPushButton
    from wp.app import creation_view as cv
    from test_p82_ui import creation
    _s, w = world("copy", "empty")
    win, real = creation(w, "Zed"), cv.listed
    win.session.set_race("ankalian_survivor")
    cv.listed = lambda s, kind: ()
    try:
        at = cv.STEPS.index("race")
        win.go(at)
        kit.settle()
        page = win.pages[at]
        words = [x.text() for x in page.findChildren(QLabel)]
        takes = [b for b in page.findChildren(QPushButton) if str(b.property("focus_key") or "").startswith("copy_take")]
    finally:
        cv.listed = real
    win.close()
    return w.tr("creation.nothing") in words, len(takes)


@S.case("spells", "the whole catalog of the spells on its tab: a change that says nothing about it draws no row again and makes no hover; the "
        "hover comes when the mouse asks; another price draws it again", (True, 0, 0, True, True, True))
def _():
    from PySide6.QtCore import QEvent, QPoint
    from PySide6.QtGui import QHelpEvent
    from PySide6.QtWidgets import QApplication
    s, w = world("spells", "witch")
    w.resize(1600, 900)
    w.show()
    w.blocks["tabs"].open_tab("spells") if hasattr(w.blocks["tabs"], "open_tab") else None
    page = w.blocks["tabs"].tab_page("spells")
    page.show_data(page._tr, s)
    page.mode.setCurrentIndex(page.mode.count() - 1)
    kit.settle()
    page.show_data(page._tr, s)
    drawn, tips, fill, tip = [], [], page.fill, page.spell_tip
    page.fill = lambda *a: drawn.append(1) or fill(*a)
    page.spell_tip = lambda *a, **k: tips.append(1) or tip(*a, **k)
    s.dispatch("adjust_value", resource="hp", delta=-1)
    page.show_data(page._tr, s)
    quiet = len(drawn), len(tips)
    view, item = page.table.viewport(), page.table.item(0, 0)
    before = item.toolTip()
    at = page.table.visualItemRect(item).center()
    QApplication.sendEvent(view, QHelpEvent(QEvent.ToolTip, QPoint(at), view.mapToGlobal(at)))
    after = item.toolTip()
    page.search.setText("ray of")
    kit.settle()
    out = len(page.rows) > 0, *quiet, before == "" and len(after) > 20, len(tips) == 1, len(drawn) >= 1
    w.close()
    return out


if __name__ == "__main__":
    sys.exit(S.run())
