"""Package 94: the new main screen for the tests: heroes(name) -> (session, window), and grid(window): what the script of the grid
measures: the blocks, the left edges and the widths of their buttons, overlaps, cut words, small texts, scroll bars. ASCII only."""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
for part in ("live", "model", "core"):
    sys.path.insert(0, os.path.join(HERE, "..", part))

import _p74_kit as kit  # noqa: E402
from PySide6.QtCore import QPoint, QRect  # noqa: E402
from PySide6.QtWidgets import QAbstractButton, QAbstractScrollArea, QLabel, QWidget  # noqa: E402

from wp.app.session import Session  # noqa: E402
from wp.ui import ns_kit as nk  # noqa: E402
from wp.ui import ns_techniques as nt  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

TMP = tempfile.mkdtemp(prefix="wp_ns_")
SIZES = ((1366, 768), (1024, 768), (1536, 800), (1920, 1080))
SCALES = (1.0, 1.25)
MOST = 4                               # "at most 4 widths and 4 left edges in a block"
NEAR = 2                               # px: the same edge
LEAST_TEXT = 12
TITLES = ()                            # the statuses are names from the data: they may be cut
settle = kit.settle


def character(name):
    if name == "empty":
        return None
    import p94_heroes as p93_heroes
    return p93_heroes.build(name)


def window(name, size=(1366, 768), scale=1.0, screen="new", fight=False, editor=False, tag=""):
    for old in kit.QAPP.topLevelWidgets():
        old.close()
    folder = tempfile.mkdtemp(prefix=(tag or name) + "_", dir=TMP)
    s = Session(os.path.join(folder, "characters"), os.path.join(folder, "settings"))
    for key, value in (("language", "ru"), ("screen", screen), ("hints_off", True), ("ui_scale", scale)):
        s.settings("settings_set", key=key, value=value)
    if name == "clementine":
        return _open(s, kit.mk.PATH, size, fight, editor)
    ch = character(name)
    s.new_player("hero")
    if ch is not None:
        s.character = ch
    return _show(s, size, fight, editor)


def _open(s, path, size, fight, editor):
    import shutil
    os.makedirs(s.characters_dir, exist_ok=True)
    shutil.copy(path, os.path.join(s.characters_dir, "clementine.json"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.files.open_name("clementine")
    return _show(s, size, fight, editor, w)


def _show(s, size, fight, editor, w=None):
    w = w or MainWindow(s, quiet=True, system_dark=True)
    w.resize(*size)
    w.show()
    if fight and not s.view("combat")["in_combat"]:
        assert s.dispatch("start_combat").ok
    if editor:
        s.set_editor_mode(True)
    settle(6)
    w.refit()
    settle(6)
    return s, w


# ---------------------------------------------------------------- the grid
def rect_in(w, top):
    return QRect(w.mapTo(top, QPoint(0, 0)), w.size())


def seen(w, top):
    """The part of a widget that is on the screen (inside of every scrolling part)."""
    r, p = rect_in(w, top), w.parentWidget()
    while p is not None and p is not top:
        if isinstance(p.parentWidget(), QAbstractScrollArea) and p.parentWidget().viewport() is p:
            r = r.intersected(rect_in(p, top))
        p = p.parentWidget()
    return r


def shown(top, kind):
    return [w for w in top.findChildren(kind) if w.isVisibleTo(top) and w.width() > 1 and w.height() > 1 and not seen(w, top).isEmpty()]


def edges(numbers):
    """How many different numbers, those within NEAR px count as one."""
    out = []
    for n in sorted(numbers):
        if not out or n - out[-1] > NEAR:
            out.append(n)
    return out


OWN = ("arrow", "small", "square")     # the arrows, the series, the squares have places of their own (the drawing)


def buttons(block):
    """The buttons that stand on the columns: without the tabs at the top (70 / 78 / 104 px of the drawing) and the small drop."""
    skip = list(getattr(block, "tabs", {}).values()) if isinstance(getattr(block, "tabs", None), dict) else []
    return [b for b in shown(block, nk.Button) if b.property("ns") not in OWN and b not in skip and b.text() and b.property("look") != "pick"
            and not isinstance(b.parentWidget(), nt.Folded)]        # signs without a word, the parts of a strip, the unfolded techniques


def grid(w):
    """{block: {"lefts", "widths", "over", "small", "bars", "outside"}} of the new board."""
    out, board = {}, w.board
    for bid, b in list(board.parts.items()):
        if not b.isVisibleTo(board):
            continue
        rows, every = buttons(b), shown(b, QAbstractButton)
        rects = [(x, rect_in(x, b)) for x in every]
        over = [(text(x), text(y)) for i, (x, r) in enumerate(rects) for y, q in rects[i + 1:]
                if r.intersects(q) and not x.isAncestorOf(y) and not y.isAncestorOf(x)]
        out[bid] = {"lefts": edges([rect_in(x, b).x() for x in rows]), "widths": edges([x.width() for x in rows]), "over": over,
                    "small": [text(x) for x in shown(b, QLabel) if x.text().strip() and x.fontInfo().pixelSize() < LEAST_TEXT],
                    "outside": [text(x) for x, r in rects if r.right() > b.width() or r.x() < 0],
                    "bars": sum(1 for a in shown(b, QAbstractScrollArea) if a.horizontalScrollBar().isVisibleTo(a))}
    return out


def text(w):
    return w.full if hasattr(w, "full") else w.text() if hasattr(w, "text") and not isinstance(w.text, str) else str(getattr(w, "text", ""))


def cut(w):
    """The words that are cut, as (block, word)."""
    return [(bid, text(x)) for bid, b in list(w.board.parts.items()) + [("header", w.board.header)] if b.isVisibleTo(w.board)
            for x in shown(b, QWidget) if isinstance(x, (nk.Button, nk.Elided)) and x.cut() and not (bid == "statuses" and x.text() not in TITLES)]


def blocks_apart(w):
    """The blocks that lie over one another."""
    r = [(k, QRect(*v)) for k, v in w.board.done["rects"].items()]
    return [(a, b) for i, (a, x) in enumerate(r) for b, y in r[i + 1:] if x.intersects(y)]


def empty_part(block, near=10):
    """The share of a block that is empty: its picture without `near` px round everything drawn (ux2 L4)."""
    from PySide6.QtGui import QImage, QRegion
    img = block.grab().toImage().convertToFormat(QImage.Format_RGB32)
    ground, step = img.pixel(4, img.height() // 2), 4
    region = QRegion()
    for y in range(4, img.height() - 4, step):
        for x in range(4, img.width() - 4, step):
            if img.pixel(x, y) != ground:
                region += QRegion(QRect(x - near, y - near, 2 * near + step, 2 * near + step))
    filled = sum(r.width() * r.height() for r in region.intersected(QRect(0, 0, img.width(), img.height())))
    return 1 - filled / (img.width() * img.height())
