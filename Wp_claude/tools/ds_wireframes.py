"""Packages 65 and 66 (UI/DESIGN_SYSTEM.md section 15, stage 1): the wireframes of the new screens, drawn offscreen with Qt
from the layout spec (wp/ui/layout_spec.py). Boxes with names and sizes, no beauty, own neutral colours (the themes are
stage 2). The main window of the program does NOT use any of this yet.

python Wp_claude/tools/ds_wireframes.py  -> Wp_claude/tests/ui_shots/ds_wire_<case>_<width>.png (4 characters x 5
window sizes), ds_wire_clementine_1024_params.png (the switch of the small window on the other block), ds_wire_sheet_<case>.png (section 8), ds_wire_lite_<case>.png (section 9); UI/WIREFRAMES.md shows them.
"""
import os
import sys
import tempfile

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tests", "core"))
import wp_tmp  # noqa: E402,F401  one place for the temporary folders

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
for p in (ROOT, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
FONTS = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
if os.path.isdir(FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", FONTS)

from PySide6.QtCore import QRect, Qt  # noqa: E402
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPen, QPixmap  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

import demo_characters  # noqa: E402
import ds_inner  # noqa: E402
import ds_pages  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.ui import layout_facts, layout_need, layout_spec  # noqa: E402

SIZES = ((1024, 700), (1280, 720), (1366, 768), (1920, 1080), (2560, 1440))
OUT = os.path.join(HERE, "..", "tests", "ui_shots")
BACK, BLOCK, LINE, TEXT, MUTED = "#15181d", "#232830", "#7d8896", "#e8ecf1", "#aab4c0"
FILL = {"cell": "#2f3640", "button": "#323a45", "main": "#3d5a80", "tab": "#323a45", "tube": "#4a5563",
        "square": "#6b7f95", "work": "#1b1f26", "example": None}
BOLD = ("title", "number", "main")
NEW_PLAYER = "warrior"                 # this case shows the first-run line, the other players have closed it
MENU_GAP = "     "
APP = None


def app():
    global APP
    APP = QApplication.instance() or APP or QApplication([])
    return APP


def font(px, bold=False):
    f = QFont("Segoe UI")
    f.setPixelSize(int(px))
    f.setBold(bold)
    return f


def measure(text, px):
    """The real width of a text; titles and numbers are bold from 14 px up (section 12.2)."""
    return QFontMetrics(font(px, px >= 14)).horizontalAdvance(text) + 1


def tr(key, **params):
    return i18n.t(key, "ru", **params)


def cases(folder):
    """((case id, facts), ...) of the four demo characters (tools/demo_characters.py)."""
    out = []
    for cid, make in demo_characters.CASES:
        s = Session(os.path.join(folder, cid, "characters"), os.path.join(folder, cid, "settings"))
        s.character = make()
        if cid != NEW_PLAYER:
            s.settings("hint_dismiss", hint_id=layout_facts.HINT)
        f = layout_facts.facts(s)
        f["tr"] = tr
        out.append((cid, f))
    return tuple(out)


def frame(p, x, y, w, h, fill, line=LINE, dash=False):
    pen = QPen(QColor(line))
    pen.setStyle(Qt.DashLine if dash else Qt.SolidLine)
    p.setPen(pen)
    p.setBrush(QColor(fill) if fill else Qt.NoBrush)
    p.drawRect(QRect(x, y, w - 1, h - 1))


def paint(p, it):
    """One inner item of a block."""
    kind = it["kind"]
    if kind == "dash":
        pen = QPen(QColor(LINE))
        pen.setStyle(Qt.DashLine)
        p.setPen(pen)
        p.drawLine(it["x"], it["y"], it["x"], it["y"] + it["h"])
    elif kind in FILL:
        frame(p, it["x"], it["y"], it["w"], it["h"], FILL[kind], LINE if kind != "work" else "#3a424d", kind == "example")
    if it["text"]:
        p.setFont(font(it["px"], it["px"] >= 14))
        p.setPen(QColor(MUTED if kind == "muted" else TEXT))
        side = {"left": Qt.AlignLeft, "center": Qt.AlignHCenter, "right": Qt.AlignRight}[it["align"]]
        p.drawText(QRect(it["x"], it["y"], it["w"], it["h"]), int(side | Qt.AlignVCenter | Qt.TextWordWrap), it["text"])


def size_tag(p, rect, name="", top=False, inset=0):
    """Every block carries its name and its size in px; a block too low for a second line gets it in its line."""
    x, y, w, h = rect
    text = ("%s  " % name if name else "") + "%d\u00d7%d" % (w, h)
    f = font(12)
    tw = QFontMetrics(f).horizontalAdvance(text) + 8
    low = y + h - 17 if inset or not (top or h <= 40) else y + 5
    at = QRect(x + w - tw - 2 - inset, low, tw, 15)
    p.setFont(f)
    p.fillRect(at, QColor("#5b3a1e"))
    p.setPen(QColor("#ffd9a8"))
    p.drawText(at, Qt.AlignCenter, text)


def canvas(w, h, back=BACK):
    app()
    pm = QPixmap(w, h)
    pm.fill(QColor(back))
    return pm


def fullscreen(facts, width, height):
    """(picture, plan) of the Fullscreen mode."""
    app()
    got = layout_spec.plan(width, height, facts, measure)
    pm = canvas(width, height)
    p = QPainter(pm)
    p.setFont(font(13))
    p.setPen(QColor(MUTED))
    p.drawText(QRect(12, 0, width, got["sizes"]["menu"]), int(Qt.AlignLeft | Qt.AlignVCenter),
               MENU_GAP.join(tr(k) for k in layout_spec.SPEC["menu"]))
    for bid in layout_spec.blocks():
        if bid not in got["rects"]:
            continue
        x, y, w, h = got["rects"][bid]
        frame(p, x, y, w, h, BLOCK)
        for it in ds_inner.items(bid, got, tr):
            paint(p, it)
        own = bid in ("header", "quick", "tabs", "actions", "hint", "strip")       # blocks without their own title line
        size_tag(p, got["rects"][bid], tr("layout.block." + bid) if own else "", bid == "statuses",
                 layout_need.hint_button(got["ctx"]) if bid == "hint" else 0)
    p.end()
    return pm, got


def page(items, width, height, checker=False):
    """A picture of ready items (the character sheet, the overlay)."""
    pm = canvas(width, height)
    p = QPainter(pm)
    if checker:
        for cy in range(0, height, 24):
            for cx in range(0, width, 24):
                p.fillRect(cx, cy, 24, 24, QColor("#6d7480" if (cx + cy) // 24 % 2 else "#8b929d"))
    for it in items:
        if it["kind"] == "panel":
            p.setOpacity(0.85 if checker else 1)
            frame(p, it["x"], it["y"], it["w"], it["h"], BLOCK)
            p.setOpacity(1)
        else:
            paint(p, it)
    for it in items:
        if it["kind"] == "panel" and it.get("tag", True):
            size_tag(p, (it["x"], it["y"], it["w"], it["h"]), it["name"])
    p.end()
    return pm


def save(pm, name):
    path = os.path.join(OUT, name)
    if not pm.save(path):
        raise IOError(path)
    return path


def main():
    made = []
    with tempfile.TemporaryDirectory() as folder:
        for cid, facts in cases(folder):
            for w, h in SIZES:
                pm, got = fullscreen(facts, w, h)
                made.append(save(pm, "ds_wire_%s_%d.png" % (cid, w)))
                print("%-10s %dx%d: %s, squeeze %s, abilities %s, state %s, fits %s, widest gap %d, tabs %dx%d" % (
                    cid, w, h, got["breakpoint"], got["squeeze"], got["stats"], got["state"], got["fits"],
                    layout_spec.widest_gap(got), got["rects"]["tabs"][2], got["rects"]["tabs"][3]))
            if cid == "clementine":
                w, h = SIZES[0]
                pm, _got = fullscreen(dict(facts, switch_pick="params"), w, h)
                made.append(save(pm, "ds_wire_%s_%d_params.png" % (cid, w)))
            items, w, h = ds_pages.sheet(facts, tr, measure)
            made.append(save(page(items, w, h), "ds_wire_sheet_%s.png" % cid))
            items, w, h = ds_pages.lite(facts, tr, measure)
            made.append(save(page(items, w, h, True), "ds_wire_lite_%s.png" % cid))
    print("pictures %d" % len(made))
    return 0


if __name__ == "__main__":
    sys.exit(main())
