"""Package 79 part 0b: the big tabs take the whole window by themselves in a small window and give it back; combat, the
setting, "Fold", Esc; the Training tab in two columns; the Catalog window of a small main window.
Run: python Wp_claude/tests/ui/test_p79b.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _p74_kit as kit  # noqa: E402

from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402

from wp.ui.page_window import open_page  # noqa: E402
from wp.ui.shell_data import SHELL  # noqa: E402

S = Suite("test_p79b")
BETWEEN = SHELL["big_tabs"]["tabs"]


def rects(w):
    """The rectangles of all blocks that are shown."""
    kit.settle()
    out = {bid: b.geometry().getRect() for bid, b in w.blocks.items() if not b.isHidden()}
    out["board"] = (w.board.width(), w.board.height())
    return out


def tabs(w):
    return w.blocks["tabs"]


def press(w, tab):
    """A real press of the tab button (or through "More")."""
    block = tabs(w)
    i = block.tabs.index(tab)
    button = block.bar.buttons[i]
    if button.isVisible():
        QTest.mouseClick(button, Qt.LeftButton)
    else:
        block.open_more()[tab].trigger()
    kit.settle()


def whole(w):
    """The block of the tabs alone under the header."""
    kit.settle()
    return w.expanded == "tabs" and w.blocks["tabs"].isVisible() and not w.blocks["combat"].isVisible()


def fresh(tag, size=(1366, 768), before=None):
    s, w = kit.hero(tag, size, before=before)[:2]
    press(w, "skills")
    return s, w


def back_again(size):
    """For every listed tab: it takes the window; another tab gives the exact layout back. In a wide window: nothing."""
    s, w = fresh("back%d" % size[0], size)
    before = rects(w)
    grew, same = [], []
    for tab in BETWEEN:
        if tab not in tabs(w).open_tabs():
            continue
        press(w, tab)
        grew.append(whole(w))
        press(w, "skills")
        same.append(rects(w) == before)
    return all(grew), all(same), len(grew) >= 8


for _size, _expect in (((1024, 768), (True, True, True)), ((1366, 768), (True, True, True)),
                       ((1920, 1080), (False, True, True))):
    S.case("back-%d" % _size[0], "%dx%d: the listed tabs take the window (below 1600) and every one gives the layout back" % _size,
           _expect)(lambda size=_size: back_again(size))


@S.case("list", "the list is the one of the owner; every one has the button; other tabs do not expand", (True, True, True))
def _():
    s, w = fresh("list")
    quiet = []
    for tab in ("skills", "spells", "inventory", "injuries", "doll"):
        if tab in tabs(w).open_tabs():
            press(w, tab)
            quiet.append(w.expanded is None)
    buttons = []
    for tab in BETWEEN:
        page = tabs(w).tab_page(tab)
        buttons.append(page.expand_button is not None)
    return (tuple(BETWEEN) == ("training", "downtime", "class", "race", "feats", "abilities", "narrative", "drives", "journal", "base"),
            all(quiet), all(buttons))


@S.case("fold-button", "Fold is remembered for this tab only; Expand by hand works and another tab keeps it", True)
def _():
    s, w = fresh("fold")
    press(w, "training")
    page = tabs(w).pages["training"]
    out = [whole(w), page.expand_button.text() == w.tr("tabs_page.collapse")]
    QTest.mouseClick(page.expand_button, Qt.LeftButton)
    kit.settle()
    out += [w.expanded is None, page.expand_button.text() == w.tr("tabs_page.expand")]
    press(w, "skills")
    press(w, "training")
    out.append(w.expanded is None)                       # not wanted now
    press(w, "class")
    out.append(whole(w))                                 # another tab still does
    press(w, "skills")
    QTest.mouseClick(tabs(w).pages["skills"].expand_button, Qt.LeftButton)     # by hand: as before this package
    kit.settle()
    press(w, "inventory")
    out.append(whole(w))
    return all(out)


@S.case("esc", "Esc folds and is remembered like the button", (True, True))
def _():
    s, w = fresh("esc")
    press(w, "class")
    QTest.keyClick(w, Qt.Key_Escape)
    kit.settle()
    folded = w.expanded is None
    press(w, "skills")
    press(w, "class")
    return folded, w.expanded is None


@S.case("combat", "never in combat; starting a combat folds what was expanded by itself", (True, True, True))
def _():
    s, w = fresh("combat")
    press(w, "journal")
    was = whole(w)
    assert s.dispatch("start_combat").ok
    kit.settle()
    folded = w.expanded is None and w.blocks["combat"].isVisible()
    press(w, "training")
    stayed = w.expanded is None
    assert s.dispatch("end_combat").ok
    press(w, "class")
    return was, folded, stayed and whole(w)


@S.case("wider", "a window made wider folds back; made narrower nothing happens until a tab is chosen", (True, True, True))
def _():
    s, w = fresh("wider")
    press(w, "training")
    w.resize(1920, 1080)
    kit.settle()
    folded = w.expanded is None
    w.resize(1366, 768)
    kit.settle()
    nothing = w.expanded is None
    press(w, "training")                                 # the open tab pressed again
    return folded, nothing, whole(w)


@S.case("setting", "always: a wide window too; never: nothing, and what was expanded folds; default in a small window",
        ("small", True, True, True))
def _():
    s, w = fresh("setting", (1920, 1080))
    default = s.setting("big_tabs")
    assert w.set_setting("big_tabs", "always").ok
    press(w, "class")
    always = whole(w)
    assert w.set_setting("big_tabs", "never").ok
    kit.settle()
    folded = w.expanded is None
    w.resize(1024, 768)
    kit.settle()
    press(w, "race")
    return default, always, folded, w.expanded is None


@S.case("scale", "the limit is in units of the interface scale: 1920 at 150 % is a small window", True)
def _():
    s, w = fresh("scale", (1920, 1080))
    assert w.set_setting("ui_scale", 1.5).ok
    kit.settle()
    press(w, "training")
    return whole(w)


def columns(w):
    page = tabs(w).pages["training"]
    kit.settle()
    left, right = page.left.geometry(), page.right.geometry()
    return page, left.right() < right.left()


@S.case("training-columns", "1560x900 expanded: the catalog and beside it the mastery, seen without scrolling; 1366 "
        "(package 87A, owner: too small beside the table) and 1024: one column", (True, True, True, True, True))
def _():
    s, w = fresh("columns")
    w.resize(1560, 900)
    press(w, "training")
    kit.settle()
    page, side = columns(w)
    area = tabs(w).areas["training"]
    view = area.viewport().height()
    seen = all(x.isVisible() and x.mapTo(area.viewport(), x.rect().topLeft()).y() + 60 <= view
               for x in (page.mastery, page.catalog))
    no_scroll = area.verticalScrollBar().maximum() == 0
    one = []
    for size in ((1366, 768), (1024, 768)):
        w.resize(*size)
        kit.settle()
        one.append(not columns(w)[1])
    return side, seen, no_scroll, all(one), whole(w)


@S.case("catalog-window", "below the limit the Catalog opens with the size and the place of the main window (inside the "
        "screen); a size given by hand is kept; a wide window: as before", (True, True, True))
def _():
    s, w = fresh("catalog")
    w.setGeometry(10, 40, 700, 500)
    kit.settle()
    pw = open_page(w, "catalogs")
    avail = w.screen().availableGeometry()
    g, main = pw.geometry(), w.geometry()
    same = (g.width() >= min(main.width(), avail.width()) and g.x() == max(avail.left(), min(main.x(), avail.right() + 1
                                                                                           - min(main.width(), avail.width()))))
    pw.resize(650, 420)
    pw.done(0)
    kit.settle()
    w.page_windows.clear()
    kept = open_page(w, "catalogs")
    hand = tuple(s.setting("dialog_sizes").get("page:catalogs") or ()) == (650, 420)
    w.page_windows.clear()
    w.set_setting("dialog_sizes", {})
    w.resize(1560, 900)
    kit.settle()
    wide = open_page(w, "catalogs")
    return same, hand and kept.width() < 1000, wide.width() < 1900


if __name__ == "__main__":
    sys.exit(S.run())
