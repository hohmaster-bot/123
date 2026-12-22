"""Package 67, parts A, B and C in the WINDOW (UI/DESIGN_ADDENDUM_1.md, UI/DESIGN_SYSTEM.md 10-12): the sizes on the real
screen (no double scaling), the least text and click area, whole words, the signs beside the colours, the states of the
components, a Windows contrast theme, the settings window by sections. The pure half: storage/test_p67a.py.
Run: python Wp_claude/tests/ui/test_p67b.py"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
for p in (os.path.join(HERE, "..", "core"), os.path.join(HERE, "..", "..", "tools"), ROOT):
    sys.path.insert(0, p)
from _runner import Suite  # noqa: E402

try:
    import PySide6  # noqa: F401
except ImportError:
    print("SKIP test_p67b: PySide6 is not installed")
    sys.exit(0)
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtCore import QPointF, Qt  # noqa: E402
from PySide6.QtGui import QColor, QFontMetrics  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QLabel, QPushButton, QVBoxLayout, QWidget  # noqa: E402

import ds_look_shots as shots  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.theme import qss, themes  # noqa: E402
from wp.ui import components as cp  # noqa: E402
from wp.ui import tab_settings as ts  # noqa: E402
from wp.ui.page_window import open_page  # noqa: E402
from wp.ui.resource_row import ClickLabel  # noqa: E402

S = Suite("test_p67b")
QAPP = shots.dw.app()
TMP = tempfile.mkdtemp(prefix="wp_p67b_")
MINUS = "\u2212"
WINS = {}


def win(cid):
    if cid not in WINS:
        WINS[cid] = shots.window(cid, TMP)
    return WINS[cid]


# ---------------------------------------------------------------- the real screen: addendum 5-8, 10
DPI = r"""
import os, sys, tempfile
sys.path[:0] = [%r, %r]
import ds_look_shots as shots
from PySide6.QtGui import QFontInfo
with tempfile.TemporaryDirectory() as d:
    w = shots.window("warrior", d)
    out = []
    for scale in (1.0, 1.5):
        w.set_setting("ui_scale", scale)
        shots.settle()
        lab = w.blocks["tabs"].bar.more
        out.append(QFontInfo(lab.font()).pixelSize())
    print("GOT", w.devicePixelRatioF(), out)
    w.hide()
"""


def _child(**env):
    code = DPI % (ROOT, os.path.join(ROOT, "Wp_claude", "tools"))
    r = subprocess.run([sys.executable, "-c", code], env=dict(os.environ, **env), capture_output=True, text=True)
    return next((x for x in r.stdout.splitlines() if x.startswith("GOT")), r.stderr[-400:])


S.case("no-double-scale", "addendum 1 item 8: the program counts in logical px: Windows at 150 % (Qt's factor) or 144 dpi "
       "leaves the text 13 logical px; only the program scale changes it: 13 x 1.5 = 19.5 -> 20",
       ["GOT 1.0 [13, 20]", "GOT 1.5 [13, 20]", "GOT 1.5 [13, 20]"])(
    lambda: [_child(), _child(QT_SCALE_FACTOR="1.5"), _child(QT_FONT_DPI="144")])


for _cid in shots.CASES:
    @S.case("sizes-" + _cid, "addendum 1 items 7, 8 and 4: no text under 12 px, no control under 24 x 24, no cut word: 3 "
            "densities at 1366 and 1920, the scale 80 % too", [])
    def _(cid=_cid):
        w, out = win(cid), []
        for density, size, scale in (("compact", shots.SIZES[0], 1.0), ("normal", shots.SIZES[1], 1.0),
                                     ("roomy", shots.SIZES[0], 1.0), ("compact", shots.SIZES[1], 0.8)):
            w.set_setting("ui_scale", scale)
            p = shots.problems(shots.look(w, "dark", density, size))
            out += [(density, scale, k, x) for k in ("text", "hit", "cut") for x in p[k]]
        w.set_setting("ui_scale", 1.0)
        return out


@S.case("click-least", "addendum 1 item 7: a clicked text of one letter asks for 24 x 24 and cannot be squeezed under it",
        ((24, 24), (24, 24)))
def _():
    lab = ClickLabel("1")
    return tuple((h.width(), h.height()) for h in (lab.minimumSizeHint(), lab.sizeHint()))


@S.case("other-step", "package 67: the window made larger (or smaller) without any other change: every block is measured again "
        "for the new gaps: no cut word (package 70: the roomy gap is 10 px, twice as much from 1920 when there is room; package "
        "80: at 1366 the attacks stand under the statuses, the heavy character's gaps take the first squeeze step, 10 -> 7)",
        ([], [], [20, 7]))
def _():
    w = shots.look(win("heavy"), "dark", "roomy", shots.SIZES[0])
    out, levels = [], []
    for size in (shots.SIZES[1], shots.SIZES[0]):
        w.resize(*size)
        shots.settle()
        levels.append(w.board.done["sizes"]["gap"])
        out.append([(k, x) for k in ("hit", "cut") for x in shots.problems(w)[k]])
    return out[0], out[1], levels


@S.case("sideways", "package 67 B: from 1366 wide the page never scrolls sideways and at 1024 neither (package 70)", [])
def _():
    return [(cid, d, size) for cid in shots.CASES for d in shots.DENSITIES for size in (shots.SIZES[0], shots.NARROW)
            if shots.sideways(shots.look(win(cid), "dark", d, size))]


@S.case("separation", "addendum 1 item 10, measured on the picture: the blocks stand 16 px apart (normal density) and their "
        "outline is at least 1.5 : 1 from the background", [True] * 3)
def _():
    out = []
    for theme in shots.THEMES:
        _surface, edge, gap = shots.separation(shots.look(win("warrior"), theme, "normal", shots.SIZES[1]))
        out.append(edge >= 1.5 and gap == 16)
    return out


@S.case("long-name", "package 67, 70: a long name is shown whole and does not widen the window, also at 1024", [(True, 0)] * 2)
def _():
    out = []
    for size in (shots.SIZES[0], shots.NARROW):
        w = shots.look(win("heavy"), "dark", "normal", size)
        name = w.blocks["identity"].name
        need = QFontMetrics(name.font()).horizontalAdvance(name.text())
        whole = name.width() >= need or name.height() >= name.heightForWidth(name.width()) - shots.AIR
        out.append((whole and name.text() == w.session.character.name, shots.sideways(w)))
    return out


@S.case("digits", "addendum 1 item 5: the digits are equally wide (the feature tnum is on in the window and in a dialog)",
        (1, 1, [1, 1]))
def _():
    w = win("warrior")
    from PySide6.QtGui import QFont
    tag = QFont.Tag(cp.TNUM)
    page = open_page(w, "settings")
    labels = (w.blocks["resources"].rows["hp"].value, page.page.size_value)
    return (len({QFontMetrics(x.font()).horizontalAdvance(d) for x in labels[:1] for d in "0123456789"}),
            len({QFontMetrics(x.font()).horizontalAdvance(d) for x in labels[1:] for d in "0123456789"}),
            [x.font().featureValue(tag) if x.font().isFeatureSet(tag) else 0 for x in labels])


@S.case("minus", "addendum 1 item 5: a negative number on the screen has the minus sign, never a hyphen", (True, []))
def _():
    w = shots.look(win("heavy"), "dark", "normal", shots.SIZES[1])
    texts = [x.text() for x in w.findChildren(QLabel) + w.findChildren(QPushButton) if x.isVisible()]
    return any(MINUS in t for t in texts), [t for t in texts if re.search(r"(?<![\w])-\d", t)]


# ---------------------------------------------------------------- addendum 3, 4: the flask
@S.case("flask", "addendum 1 items 3, 4: in each theme the flask has an outline (control_outline), its empty part is the dark "
        "tube_empty; the number of a thin flask stands on an opaque plate (surface), outside the bar", [(True,) * 4] * 3)
def _():
    from wp.ui.tube import Tube
    out = []
    for theme in shots.THEMES:
        toks = qss.scaled(themes.shipped().find(theme))
        tube = Tube("hp", "hp")
        tube.set_look("flat", "big", toks, 200, 20)
        tube.set_values(5, 20, 0, 5)
        tube.resize(200, tube.sizeHint().height())
        bar, pic = tube.bar_rect(), tube.grab().toImage()
        edge = pic.pixelColor(150, int(bar.top())).name()
        empty = pic.pixelColor(160, int(bar.center().y())).name()
        tube.set_look("flat", "thin", toks, 200, 12)
        tube.resize(200, tube.sizeHint().height())
        plate, pic = tube.plate_rect(), tube.grab().toImage()
        corner = pic.pixelColor(int(plate.left()) + 1, int(plate.top()) + 1).name()
        out.append((edge == toks["control_outline"], empty == toks["tube_empty"], corner == toks["surface"],
                    tube.bar_rect().right() < plate.left()))
    return out


# ---------------------------------------------------------------- addendum 12: colour is never the only sign
@S.case("signs", "addendum 1 item 12: a pool and the pain (the closest colours) carry their own signs and names",
        (True, "\u25c7", True, False))
def _():
    w = win("clementine")
    rows = w.blocks["resources"].rows
    pools = [r for rid, r in rows.items() if rid.startswith("pool:")]
    strip = [w.blocks["identity"].state.cells["pain"].text()[:6]]                # package 70: the state line
    pain = "\u25bc " + w.tr("number.pain")
    return (all(r.mark.isVisible() and r.label.text() for r in pools), pools[0].mark.text(), pain in strip,
            rows["hp"].mark.isVisible())


# ---------------------------------------------------------------- addendum 9: the states
def _look(theme):
    """{state: picture} of a secondary button, and the colours round it."""
    th = themes.shipped().find(theme)
    box = QWidget()
    box.setStyleSheet(qss.build_qss(th))
    lay = QVBoxLayout(box)
    b, other = QPushButton("OK"), QPushButton("No")
    lay.addWidget(b)
    lay.addWidget(other)
    box.resize(120, 90)
    box.show()
    box.activateWindow()
    other.setFocus()
    shots.settle()
    out = {"normal": b.grab().toImage()}
    b.setFocus(Qt.TabFocusReason)
    shots.settle()
    out["focus"] = b.grab().toImage()
    other.setFocus()
    at = QPointF(b.width() / 2, b.height() / 2)
    QTest.mouseMove(b, at.toPoint())
    shots.settle()
    out["hover"] = b.grab().toImage()
    QTest.mousePress(b, Qt.LeftButton)
    out["pressed"] = b.grab().toImage()
    QTest.mouseRelease(b, Qt.LeftButton)
    QTest.mouseMove(other, at.toPoint())
    other.setFocus()
    cp.kind(b, cp.SEGMENT).setCheckable(True)
    plain = b.grab().toImage()
    b.setChecked(True)
    out["selected"] = b.grab().toImage()
    out["segment"] = plain
    b.setEnabled(False)
    out["disabled"] = b.grab().toImage()
    box.hide()
    return out, qss.all_colors(th, qss.fallback_of(th))


@S.case("states", "addendum 1 item 9: normal, hover, pressed, focus, selected and disabled all look different, and the focus "
        "ring is 2 px of focus_ring", [(6, True)] * 3)
def _():
    out = []
    for theme in shots.THEMES:
        pics, colors = _look(theme)
        names = ("normal", "hover", "pressed", "focus", "selected", "disabled")
        kinds = {tuple(pics[n].pixel(x, y) for x in range(0, pics[n].width(), 2) for y in range(pics[n].height()))
                 for n in names}
        ring, mid = QColor(colors["focus_ring"]), pics["focus"].width() // 2
        out.append((len(kinds), all(pics["focus"].pixelColor(mid, y) == ring for y in (0, 1))))
    return out


@S.case("kinds", "DESIGN_SYSTEM 10.9: the three kinds in the window: to take damage is primary, a pool step secondary, to "
        "remove danger", ("primary", "", "danger", "danger"))
def _():
    w = win("clementine")
    rows = w.blocks["resources"].rows
    return (rows["hp"].button_widgets["take_damage"].property("kind"),
            rows["spirit"].button_widgets["minus"].property("kind") or "", cp.kind_of("remove"), cp.kind_of("delete"))


@S.case("say", "addendum 1 item 9: an error, a warning and a success have a sign, not only a colour",
        ["\u2716 x", "\u26a0 x", "\u2713 x", "x"])
def _():
    lab = QLabel()
    return [cp.say(lab, "x", n).text() for n in (cp.ERROR, cp.WARNING, cp.SUCCESS, "")]


# ---------------------------------------------------------------- addendum 11: Windows
SYSTEM = {"window": "#000000", "text": "#ffffff", "highlight": "#1aebff", "highlight_text": "#000000",
          "disabled": "#3ff23f"}


@S.case("windows-contrast", "addendum 1 item 11: while Windows runs a contrast theme the window has the system colours "
        "whatever theme is chosen; after it the chosen theme is back", (["#000000"] * 2, True, True))
def _():
    w = win("warrior")
    w.set_setting("theme", "dark")
    before, got = w.qss, []
    w._system_contrast = SYSTEM
    for theme in ("light", "grey_blue"):
        w.set_setting("theme", theme)
        w.apply_settings()
        got.append(w.tokens["background"])
    inside = "#1aebff" in w.qss and "#ffffff" in w.qss
    w._system_contrast = {}
    w.set_setting("theme", "dark")
    w.apply_settings()
    return got, inside, w.qss == before


@S.case("follow-system", "package 67 C: the theme 'As in the system' follows the Light / Dark mode of Windows and is the last "
        "item of the list", (True, ["dark", "light"], "dark", False))
def _():
    w = win("warrior")
    page = open_page(w, "settings").page
    box = page.w["theme"]
    last = box.itemData(box.count() - 1) == ts.SYSTEM
    page.choose_theme(ts.SYSTEM)
    got = []
    for dark in (True, False):
        w._system_dark = dark
        got.append(w.theme()["id"])
    w._system_dark = True
    page.choose_theme("dark")
    return last, got, w.session.setting("theme"), w.session.setting("theme_follow_system")


# ---------------------------------------------------------------- part C: the settings window
SECTIONS = ["settings_tab.section." + x for x in ("look", "modes", "quick", "lite", "keys", "language", "extra")]


@S.case("sections", "package 67 C: the sections on the left in the owner's order, the keys after Lite (package 76), a click opens its page on the right",
        ([i18n.t(k, "ru") for k in SECTIONS], list(range(7))))
def _():
    page = open_page(win("warrior"), "settings").page
    names = [page.sections.item(i).text() for i in range(page.sections.count())]
    shown = []
    for i in range(page.sections.count()):
        page.sections.setCurrentRow(i)
        shown.append(page.stack.currentIndex())
    page.open_section("look")
    return names, shown


@S.case("empty", "package 78 F: no empty section (Quick access is back, filled: package 79); every section holds something", (
    ["extra", "keys", "language", "lite", "look", "modes", "quick"], True))
def _():
    page = open_page(win("warrior"), "settings").page
    return (sorted(sid for sid, _k in ts.SECTIONS),
            all(sid in ("lite", "keys", "quick") or keys for sid, keys in ts.SECTIONS) and page.stack.count() == len(ts.SECTIONS))


@S.case("nothing-lost", "package 67 C: every setting the old tab had is in one of the sections, once", ([], True))
def _():
    old = ("theme", "language", "ui_scale", "font_family", "font_family_numbers", "font_size", "journal_mode", "hints_off",
           "hints_reset", "autosave", "quick_cells", "quick_columns", "editor_mode", "theme_editor", "layout_editor",
           "profile_reset", "rule_constants")
    keys = [k for _sid, ks in ts.SECTIONS for k in ks]
    return [k for k in old if k not in keys], len(keys) == len(set(keys))


@S.case("extra", "package 67 C (the owner's list): what stands under 'Extra'", [])
def _():
    extra = dict(ts.SECTIONS)["extra"]
    return [k for k in ("theme_editor", "layout_editor", "font_size", "resource_size", "hints_reset", "backups_count",
                        "backups_folder", "rule_constants", "autosave", "journal_mode") if k not in extra]


@S.case("text-size", "package 67 C: the slider 12-20: a drag shows the size in the preview only, let go = the window changes; "
        "no text under 12 px", ([12, 20], 18, 13, 18, 18))
def _():
    w = win("warrior")
    page = open_page(w, "settings").page
    s = w.session
    rng = [page.size.minimum(), page.size.maximum()]
    page.size.setSliderDown(True)
    page.size.setValue(18)
    tried, kept = page.preview.size, s.setting("font_size")
    page.size.setSliderDown(False)
    saved = s.setting("font_size")
    shots.settle()
    from PySide6.QtGui import QFontInfo
    body = QFontInfo(w.blocks["tabs"].bar.more.font()).pixelSize()
    w.set_setting("font_size", 13)
    return rng, tried, kept, saved, body


@S.case("density", "package 67 C: the three densities change the gap between the blocks at once: 12 / 16 / 20", [12, 16, 20])
def _():
    w = shots.look(win("warrior"), "dark", "normal", shots.SIZES[1])
    page = open_page(w, "settings").page
    box, out = page.w["density"], []
    for i in range(box.count()):
        box.setCurrentIndex(i)
        box.activated.emit(i)
        shots.settle()
        out.append(w.board.done["sizes"]["gap"])
    w.set_setting("density", "normal")
    return out


@S.case("flask-size", "package 67 C: the exact height of the HP flask is set under 'Extra' and the flask takes it (package "
        "70: always, nothing shrinks it)", (40, 40))
def _():
    w = shots.look(win("warrior"), "dark", "normal", shots.SIZES[1])
    page = open_page(w, "settings").page
    spin = page.flasks["hp", 1]
    spin.setValue(40)
    spin.editingFinished.emit()
    shots.settle()
    got = dict(w.session.setting("resource_size"))["hp"][1], w.blocks["resources"].rows["hp"].tube.bar_height
    page.set("resource_size", dict(w.session.setting("resource_size"), hp=[240, 26]))
    return got


@S.case("settings-fit", "package 67 C: no word of the settings window is cut and no control is under 24 px, at 100 and 150 %", [])
def _():
    w, out = win("warrior"), []
    for scale in (1.0, 1.5):
        w.set_setting("ui_scale", scale)
        dlg = open_page(w, "settings")
        dlg.adjustSize()
        dlg.show()
        for sid, _keys in ts.SECTIONS:
            dlg.page.open_section(sid)
            shots.settle()
            out += [(scale, sid, x) for x in shots.cut_texts(dlg) + shots.small_targets(dlg) + shots.small_text(dlg)]
        dlg.hide()
    w.set_setting("ui_scale", 1.0)
    return out


if __name__ == "__main__":
    code = S.run()
    for x in WINS.values():
        x.hide()
    shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(code)
