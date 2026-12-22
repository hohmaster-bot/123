"""Package 77 B: the key screens of the demo warrior (no magic), of the heavy character and of Klementin: every tab of the main window
and the main windows of their own, at 1024x768, 1366x768, 1920x1080, 2560x1440 and 3840x2160, the scale of the program 80 / 100 /
150 %, dark and light. Looked for: small texts and controls, cut words, a sideways scroll, controls that lie on each other, a control
outside its block, a window larger than the screen; empty things of a warrior (mana, spells) are not shown.
Run: python Wp_claude/tests/walkthrough/p77_screens.py [case ...]     (one line per finding, the same finding once)"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))

import ds_look_shots as look  # noqa: E402
from PySide6.QtCore import QEvent  # noqa: E402
from PySide6.QtWidgets import QAbstractButton, QAbstractSpinBox, QComboBox, QLabel, QLineEdit, QTableWidget, QWidget  # noqa: E402

SIZES = ((1024, 768), (1366, 768), (1920, 1080), (2560, 1440), (3840, 2160))
SCALES = (0.8, 1.0, 1.5)
if os.environ.get("P77_SIZES"):             # the scale of Windows: QT_SCALE_FACTOR=1.5 P77_SIZES=1280x720 = a 1920x1080 screen at 150 %
    SIZES = tuple(tuple(int(x) for x in s.split("x")) for s in os.environ["P77_SIZES"].split(","))
    SCALES = (1.0,)
THEMES = ("dark", "light")
SEEN = (QAbstractButton, QAbstractSpinBox, QComboBox, QLabel, QLineEdit, QTableWidget)
SHOTS = os.environ.get("P77_SHOTS")


def settle(n=4):
    look.settle(n)
    look.dw.app().sendPostedEvents(None, QEvent.DeferredDelete)     # the removed widgets really go
    look.settle(1)


def overlaps(root):
    """Two visible neighbours of one parent that lie on each other by more than a pixel; a control pushed out of its parent."""
    out, by = [], {}
    for w in root.findChildren(object):
        if isinstance(w, SEEN) and w.isVisible() and w.width() and w.height() and not look._part(w):
            by.setdefault(w.parentWidget(), []).append(w)
    for parent, kids in by.items():
        if parent is None:
            continue
        room = QWidget.rect(parent)
        for i, a in enumerate(kids):
            ra = QWidget.geometry(a)
            if QWidget.isVisible(parent) and not room.adjusted(-1, -1, 1, 1).contains(ra) and type(parent).__name__ != "QTableWidget":
                out.append(("outside", look._name(a), type(parent).__name__))
            for b in kids[i + 1:]:
                cross = ra.intersected(QWidget.geometry(b))
                if cross.width() > 1 and cross.height() > 1:
                    out.append(("overlap", look._name(a), look._name(b)))
    return out


def check(root):
    out = [("small text",) + tuple(x) for x in look.small_text(root)]
    out += [("small control",) + tuple(x) for x in look.small_targets(root)]
    out += [("cut", x[0], x[1], x[2]) for x in look.cut_texts(root)]
    return out + overlaps(root)


def windows(win):
    """The windows of their own a player opens most: (name, how to open)."""
    from wp.ui import page_window
    pages = [(k, lambda k=k: page_window.open_page(win, k)) for k in ("catalogs", "settings", "statuses", "rest", "injuries")]
    return pages + [("damage", lambda: win.blocks["resources"].open_damage())]


def main(cases):
    found, n = {}, 0

    def note(where, items):
        for it in items:
            key = (where[0], where[1]) + tuple(str(x) for x in it[:2])
            found.setdefault(key, [where, it, 0])[2] += 1
    with tempfile.TemporaryDirectory() as folder:
        for cid in cases:
            win = look.window(cid, folder)
            for theme in THEMES:
                for scale in SCALES:
                    win.set_setting("ui_scale", scale)
                    for size in SIZES:
                        look.look(win, theme, "normal", size)
                        tag = "%s %s x%s %dx%d" % ((cid, theme, scale) + size)
                        if look.sideways(win):
                            note((cid, "main", tag), [("sideways", look.sideways(win))])
                        if win.width() > size[0] or win.height() > size[1]:
                            note((cid, "main", tag), [("window larger", (win.width(), win.height()))])
                        tabs = win.blocks["tabs"]
                        for tab in tabs.tabs:
                            tabs.select(tab)
                            settle()
                            note((cid, tab, tag), check(win))
                            n += 1
                            if SHOTS and tab in ("skills", "inventory", "training"):
                                win.grab().save(os.path.join(SHOTS, tag.replace(" ", "_") + "_" + tab + ".png"))
                        if size in ((1024, 768), (1920, 1080)):
                            for name, open_ in windows(win):
                                dlg = open_() or win.blocks["resources"].dialog
                                dlg.show()
                                page = getattr(dlg, "page", None)
                                if getattr(page, "table", None) is not None and page.table.rowCount():
                                    page.table.setCurrentCell(0, 0)      # the buttons of a row are seen with a row
                                settle()
                                if dlg.width() > size[0] or dlg.height() > size[1]:
                                    note((cid, name, tag), [("window larger", (dlg.width(), dlg.height()))])
                                    dlg.resize(min(dlg.width(), size[0]), min(dlg.height(), size[1]))
                                    settle()
                                    if dlg.width() > size[0] or dlg.height() > size[1]:
                                        note((cid, name, tag), [("window cannot be smaller", (dlg.minimumSizeHint().width(),
                                                                                              dlg.minimumSizeHint().height()))])
                                note((cid, name, tag), check(dlg))
                                n += 1
                                dlg.hide()
            win.close()
            print("#", cid, "done", flush=True)
    print("screens %d, findings %d" % (n, len(found)))
    for (cid, page, *_r), (where, it, times) in sorted(found.items(), key=lambda x: str(x[0])):
        print("%s | %s | x%d | first: %s | %s" % (cid, page, times, where[2], it))
    return found


if __name__ == "__main__":
    main(sys.argv[1:] or ("warrior", "heavy", "clementine"))
