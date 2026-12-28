"""Package 67, part B: the pictures of the CURRENT main window in the new look and the checks of every one of them:
Clementine, the demo warrior, the heavy character x 3 themes x 3 densities x 1366x768 and 1920x1080 (54 pictures), and
the numbers at 1024 (no picture).

problems(win) -> {"text", "hit", "cut", "sideways": px}: the visible texts below min_font_px, the visible controls
smaller than the least click area (wp/theme/data/qss_template.json "min_target"), the cut words, how far the page scrolls sideways.
python Wp_claude/tools/ds_look_shots.py          -> Wp_claude/tests/ui_shots/ds_look_<case>_<theme>_<density>_<width>.png,
                                                    ds_settings_<section>_<theme>.png
python Wp_claude/tools/ds_look_shots.py --check  -> only the table
python Wp_claude/tools/ds_look_shots.py --main   -> main_<case>_<theme>_<width>x<height>.png (package 70: the new main window)"""
import os
import sys
import tempfile

import ds_wireframes as dw
from PySide6.QtCore import QPoint, QRect
from PySide6.QtGui import QFontInfo
from PySide6.QtWidgets import (QAbstractButton, QAbstractSpinBox, QComboBox, QLabel, QLineEdit, QPushButton, QSlider,
                               QTabBar, QToolButton)

import demo_characters
from wp.app.session import Session
from wp.theme import qss
from wp.ui.resource_row import ClickLabel
from wp.ui.window import MainWindow

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tests", "core"))
import wp_tmp  # noqa: E402,F401  one place for the temporary folders

CASES = ("clementine", "warrior", "heavy")
THEMES = ("dark", "light", "grey_blue")
DENSITIES = ("compact", "normal", "roomy")
SIZES = ((1366, 768), (1920, 1080))
NARROW = (1024, 768)
MAIN = ("clementine", "heavy"), ("dark", "light"), (NARROW,) + SIZES         # package 70, part F
TEXTS = (QLabel, QAbstractButton, QLineEdit, QAbstractSpinBox, QComboBox, QTabBar)
CONTROLS = (QAbstractButton, QAbstractSpinBox, QComboBox, QSlider, QTabBar, ClickLabel)
AIR = 2                          # px of empty air over the capital letters: the words are not cut
EDGE_Y = 40                      # where the block is measured, px under its top (in every window)
PARTS = (QAbstractSpinBox, QComboBox)            # the field inside such a control is a part of it


def settle(n=6):
    for _ in range(n):
        dw.app().processEvents()


def window(cid, folder):
    """The main window with one demo character, Russian, the hints off (a hint is shown once)."""
    dw.app()
    s = Session(os.path.join(folder, cid, "characters"), os.path.join(folder, cid, "settings"))
    win = MainWindow(s, quiet=True, system_dark=True)
    win.set_setting("language", "ru")
    win.set_setting("hints_off", True)
    s.character = dict(demo_characters.CASES)[cid]()
    win.refresh_all()
    win.retranslate()
    win.show()
    return win


def look(win, theme, density, size):
    win.set_setting("theme", theme)
    win.set_setting("density", density)
    win.resize(*size)
    win.apply_settings()
    settle()
    return win


def _name(w):
    text = w.text() if hasattr(w, "text") and callable(w.text) else ""
    return "%s%s %r" % (type(w).__name__, "#" + w.objectName() if w.objectName() else "", str(text)[:24])


def _part(w):
    p = w.parentWidget()
    return isinstance(p, PARTS) or (isinstance(p, QTabBar) and isinstance(w, QToolButton))


def small_text(root, least=None):
    """[what, px]: the visible texts of `root` that are smaller than the least size."""
    least = int(qss.load_shell()["min_font_px"]) if least is None else least
    out = []
    for w in root.findChildren(object):
        if isinstance(w, TEXTS) and w.isVisible() and not _part(w):
            if isinstance(w, (QLabel, QAbstractButton)) and not w.text():
                continue
            px = QFontInfo(w.font()).pixelSize()
            if px < least:
                out.append((_name(w), px))
    return out


def small_targets(root, least=None):
    """[what, width, height]: the visible controls smaller than the least click area."""
    least = int(qss.load_shell()["min_target"]) if least is None else least
    out = []
    for w in root.findChildren(object):
        if not isinstance(w, CONTROLS) or not w.isVisible() or _part(w):
            continue
        if isinstance(w, QTabBar):
            sizes = [(w.tabText(i), w.tabRect(i)) for i in range(w.count())]
        else:
            sizes = [(_name(w), w.rect())]
        out += [(n, r.width(), r.height()) for n, r in sizes if r.width() < least or r.height() < least]
    return out


def cut_texts(root):
    """[what, has, needs]: the visible buttons and texts that have less room than their words take."""
    out = []
    for w in root.findChildren(object):
        if not isinstance(w, (QLabel, QPushButton)) or not w.isVisible() or not w.text():
            continue
        if isinstance(w, QLabel) and w.wordWrap():
            has, needs = (0, w.height()), (0, w.heightForWidth(w.width()))
        else:
            hint = w.minimumSizeHint()
            has, needs = (w.width(), w.height()), (hint.width(), hint.height())
        if has[0] < needs[0] or has[1] < needs[1] - AIR:
            out.append((_name(w), has, needs))
    return out


def sideways(win):
    return win.scroll.horizontalScrollBar().maximum()


def problems(win):
    return {"text": small_text(win), "hit": small_targets(win), "cut": cut_texts(win), "sideways": sideways(win)}


def _lum(c):
    def f(v):
        v /= 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(c.red()) + 0.7152 * f(c.green()) + 0.0722 * f(c.blue())


def ratio(a, b):
    hi, lo = sorted((_lum(a), _lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def separation(win):
    """(block : background, outline : background, the least gap between two blocks in px), measured on the picture of
    the window (addendum 10): the pixels of the first block and beside it, not the tokens."""
    img = win.grab().toImage()
    block = win.blocks["resources"]
    at = block.mapTo(win, QPoint(0, 0))
    y = at.y() + EDGE_Y
    inside, edge, outside = (img.pixelColor(at.x() + dx, y) for dx in (3, 0, -3))
    parts = [win.board.header] + [b for b in win.board.parts.values()]
    rects = [QRect(b.mapTo(win, QPoint(0, 0)), b.size()) for b in parts if b.isVisible()]
    gaps = []
    for a in rects:
        for b in rects:
            if a is not b and a.right() < b.left() and a.top() < b.bottom() and b.top() < a.bottom():
                gaps.append(b.left() - a.right() - 1)
            if a is not b and a.bottom() < b.top() and a.left() < b.right() and b.left() < a.right():
                gaps.append(b.top() - a.bottom() - 1)
    return round(ratio(inside, outside), 2), round(ratio(edge, outside), 2), min(gaps)


def settings_shots(folder):
    """ds_settings_<section>_<theme>.png: the settings window, the section Look in the three themes, Extra in the dark."""
    from wp.ui.page_window import open_page
    win = window("warrior", os.path.join(folder, "settings"))
    for theme, sections in (("dark", ("look", "extra")), ("light", ("look",)), ("grey_blue", ("look",))):
        look(win, theme, "normal", SIZES[0])
        dlg = open_page(win, "settings")
        dlg.adjustSize()
        dlg.show()
        for sid in sections:
            dlg.page.open_section(sid)
            settle()
            dw.save(dlg.grab(), "ds_settings_%s_%s.png" % (sid, theme))
        dlg.hide()
    win.hide()


def main_shots():
    """The new main window for the report of package 70, the normal density."""
    cases, themes, sizes = MAIN
    with tempfile.TemporaryDirectory() as folder:
        for cid in cases:
            win = window(cid, folder)
            for theme in themes:
                for size in sizes:
                    look(win, theme, "normal", size)
                    dw.save(win.grab(), "main_%s_%s_%dx%d.png" % ((cid, theme) + size))
            win.hide()
    return 0


def main(shots=True):
    bad = 0
    with tempfile.TemporaryDirectory() as folder:
        for cid in CASES:
            win = window(cid, folder)
            for theme in THEMES:
                for density in DENSITIES:
                    for size in SIZES + (NARROW,):
                        look(win, theme, density, size)
                        p = problems(win)
                        sep = separation(win)
                        down = win.scroll.verticalScrollBar().maximum()
                        print(cid, theme, density, "%dx%d" % size, "text<12:", len(p["text"]), "hit<24:", len(p["hit"]), "cut:", len(p["cut"]),
                              "sideways:", p["sideways"], "down:", down, "plan:", win.board.done["breakpoint"], win.board.done["squeeze"],
                              "board %dx%d" % (win.board.width(), win.board.height()), "separation:", *sep)
                        for row in (p["text"] + p["hit"] + p["cut"]):
                            print("    ", row)
                        bad += len(p["text"]) + len(p["hit"]) + len(p["cut"])
                        if shots and size != NARROW:
                            dw.save(win.grab(), "ds_look_%s_%s_%s_%d.png" % (cid, theme, density, size[0]))
            win.hide()
        if shots:
            settings_shots(folder)
    print("too small or cut:", bad)
    return 0


if __name__ == "__main__":
    sys.exit(main_shots() if "--main" in sys.argv else main("--check" not in sys.argv))
