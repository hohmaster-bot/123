"""Package 74, part A through the WINDOW: the place, the size (only in the editor mode) and the look of the quick access panel, the
saving of a setting, the old saves. Screenshots quick_<width>_<theme>.png, quick_edit_dark.png, quick_chooser_dark.png.
Run: python Wp_claude/tests/ui/test_p74d.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
from _p74_kit import (CHARS, QFontMetrics, QPoint, QSizeGrip, QSplitter, QTest, Qt, RIGHT,  # noqa: E402
                      BOTTOM, SHOTS, click, hero, put, qc, settle, things)

S = Suite("test_p74d")


@S.case("place", "the panel stands at the very bottom of its column and is no higher than its row", ([0, 0, 0], True))
def _():
    s, w, p = hero("place")
    b, off, low = w.blocks["quick_access"], [], True
    for size in ((1024, 768), (1366, 768), (1920, 1080)):
        w.resize(*size)
        settle()
        off.append(max(x.geometry().bottom() for x in w.blocks.values() if x.isVisible()) - b.geometry().bottom())
        low = low and b.height() <= 48 + 24
    return off, low


@S.case("save_retry", "a file held by another program for a moment (Windows): the change of the settings is saved, not lost; one "
        "that stays held is refused and the old one stays", (True, 12, False, 12))
def _():
    s, w, p = hero("retry")
    real, left = os.replace, [2]

    def held(a, b):
        if left[0] > 0:
            left[0] -= 1
            raise PermissionError(5, "held")
        return real(a, b)
    os.replace = held
    try:
        one = w.session_settings("profile_set", mode="classic", pid="default", quick_cells=12).ok
        n, left[0] = s.profile("classic")["quick_cells"], 1000
        two = s.settings("profile_set", mode="classic", pid="default", quick_cells=20).ok
    finally:
        os.replace = real
    return one, n, two, s.profile("classic")["quick_cells"]


# ------------------------------------------------------------------ the size: only in the editor mode
def drag(edge, dx, dy):
    a = edge.rect().center()
    QTest.mousePress(edge, Qt.LeftButton, Qt.NoModifier, a)
    QTest.mouseMove(edge, a + QPoint(dx, dy))
    QTest.mouseRelease(edge, Qt.LeftButton, Qt.NoModifier, a + QPoint(dx, dy))
    settle()


@S.case("resize", "the editor mode: the right edge dragged by two cells: 8 -> 10; the bottom one by a row: 2 rows of 10 = 20 "
        "cells; the gear: 12 cells in 3 rows = 4 columns; the limits 4-24; the kept cells stay",
        ((10, 10), (20, 10), (12, 4, 3), (4, 24), "rest"))
def _():
    s, w, p = hero("resize", (1920, 1080))
    put(p, 0, "command", "rest")
    s.set_editor_mode(True)
    settle()
    step = p.cells[1].x() - p.cells[0].x()
    drag(p.edges[RIGHT], 2 * step, 0)
    a = p.data["cells"], p.data["columns"]
    drag(p.edges[BOTTOM], 0, step)
    b = p.data["cells"], p.data["columns"]
    w.blocks["quick_access"].gear.click()
    dlg = p.dialog
    dlg.count.setValue(12)
    dlg.rows.setValue(3)
    dlg.accept()
    c = p.data["cells"], p.data["columns"], p.data["rows"]
    return a, b, c, (dlg.count.minimum(), dlg.count.maximum()), p.data["layout"][0]["id"]


@S.case("shrink", "fewer cells hide the last ones, more cells bring them back", (4, "rest"))
def _():
    s, w, p = hero("shrink")
    put(p, 7, "command", "rest")
    s.set_editor_mode(True)
    p.save(**qc.size_fields(s, 4, 4))
    n = p.data["cells"]
    p.save(**qc.size_fields(s, 8, 8))
    return n, p.data["layout"][7].get("id")


def _resizers(w):
    """What a mouse could drag to resize a part of the main window now."""
    out = [type(x).__name__ for c in (QSplitter, QSizeGrip) for x in w.findChildren(c) if x.isVisible()]
    return out + [e.side for e in w.blocks["quick_access"].panel.edges.values() if e.isVisible()]


@S.case("locked", "the owner: sizes only in the editor mode. Outside it: no edges, no gear, the drag does nothing, the size fields "
        "of the settings and the layout editor are off, the rows of the tabs cannot be pinned; in it all are there",
        (([], False, None, False, [False, False, False], False, False),
         (["bottom", "right"], True, [True, True, True], True, True)))
def _():
    from wp.ui.page_window import open_page
    s, w, p = hero("locked")
    page = open_page(w, "settings").page
    sizes = ("quick_cells", "quick_columns", "resource_size")
    b, tabs = w.blocks["quick_access"], w.blocks["tabs"]

    def off():
        return [page.w[k].isEnabled() for k in sizes], w.actions["layout_editor"].isEnabled(), tabs.pin_row.isVisible()

    page.refresh(s)
    out = (_resizers(w), b.gear.isVisible(), p.drag(RIGHT, 200), bool(p.open_size())) + off()
    s.set_editor_mode(True)
    settle()
    page.refresh(s)
    return out, (sorted(_resizers(w)), b.gear.isVisible()) + off()


# ------------------------------------------------------------------ the look
@S.case("texts", "every cell keeps the size 48 (40 in a small window, never below 24); the short names and the corners fit into "
        "it at 100 % and at 150 %", ([], [48, 48, 48]))
def _():
    s, w, p = hero("texts")
    layout = [("spell", x.spid, x.name) for x in s.character.spells[:20]] + \
        [("skill", k[0], k[0]) for k in s.view("skills")[:4]]
    w.session_settings("profile_set", mode="classic", pid="default", quick_cells=24, quick_columns=8,
                       quick_layout=[{"kind": k, "id": i, "name": n} for k, i, n in layout])
    bad, sides = [], []
    for scale in (1.0, 1.5):
        w.set_setting("ui_scale", scale)
        settle()
        for c in p.cells[:24]:
            big = QFontMetrics(c.corner_font())
            if big.horizontalAdvance(c.key) > c.width() - 4 or big.horizontalAdvance(c.state.count) > c.width() - 4 \
                    or c.corner_font().pixelSize() < 12 or big.horizontalAdvance(c.shown_name()) > c.width() - 4:
                bad.append((scale, c.key, c.shown_name()))
        if scale == 1.0:
            sides = [c.width() for c in p.cells[:3]]
    return bad, sides


@S.case("short", "the short name: the first letters of up to three words (a word of one letter does not count), or the first four "
        "letters of one word", ("MM", "PFE", "Fire", "CW"))
def _():
    return qc.short("Magic Missile"), qc.short("Protection From Evil, Communal"), qc.short("Fireball"), qc.short("Cure a Wound")


@S.case("old_saves", "the old saves open with the panel and an empty first cell (clementine before package 68, clementine)",
        [(8, True), (8, True)])
def _():
    out = []
    for name in ("clementine_before_68.json", "clementine.json"):
        s, w, p = hero("old_" + name, source=os.path.join(CHARS, name))
        out.append((p.data["cells"], s.character is not None and p.cells[0].state is None))
    return out


def fill(s, w, p):
    things(s)
    for i, (k, o) in enumerate((("command", "take_damage"), ("command", "heal"), ("command", "rest"),
                                ("spell", "expeditious_retreat"), ("status", "catalog:prone"), ("item", "potion"),
                                ("ability", "breath"), ("skill", "know_magic"))):
        put(p, i, k, o)
    click(p, 4)
    click(p, 6)


@S.case("shots", "the pictures quick_* are written", 8)
def _():
    n = 0
    for theme in ("dark", "light"):
        for size in ((1024, 768), (1366, 768), (1920, 1080)):
            s, w, p = hero("shot_%s_%d" % (theme, size[0]), size, theme)
            fill(s, w, p)
            settle(8)
            n += w.grab().save(os.path.join(SHOTS, "quick_%d_%s.png" % (size[0], theme)))
            if theme == "dark" and size[0] == 1366:
                p.open_chooser(3).grab().save(os.path.join(SHOTS, "quick_chooser_dark.png"))
                n += 1
                s.set_editor_mode(True)
                settle(8)
                n += w.grab().save(os.path.join(SHOTS, "quick_edit_dark.png"))
            w.close()
    return n


sys.exit(S.run())
